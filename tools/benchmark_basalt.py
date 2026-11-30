"""Run the installed Strata standard-v1 fixtures against a local Basalt server."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

STRATA = Path(os.environ.get('STRATA_TERMINAL', str(Path(os.environ['LOCALAPPDATA']) / 'Strata/terminal/current')))
CAMPAIGN = Path(os.environ.get('INKLING_CAMPAIGN', 'E:/Softwares/LLM-Benchmark/Experiments/Inkling-0.1.71'))
BASALT = Path(os.environ.get('BASALT_ROOT', 'E:/Softwares/Basalt/basalt-v0.6.0-windows-x64'))
MODELS = {
    'original': (Path('D:/Basalt/Models/Inkling-2-Mini-NVFP4-MX8.basalt'),
                 '28ec70723feaa037942a02f55b9d5e898276f3e62a3b1fa083745f932a041b99'),
    'unbound': (Path('D:/Basalt/Models/Inkling-2-Mini-Unbound-v3-NVFP4-q8.basalt'),
                '63cfce164daa9c35dd111ed28275c6f0e2a7173eaed292c9ef1636a0360072e6'),
}
PYTHON = BASALT / '.venv/Scripts/python.exe'
sys.path[:0] = [str(STRATA), str(CAMPAIGN / 'scripts')]
import psutil
import campaign as c
from owned_process import own_process_tree
from strata_cli import bench_standard as bench

def run(directory, model_name):
    model, model_hash = MODELS[model_name]
    if not model.is_file():
        raise FileNotFoundError(model)
    directory.mkdir(parents=True, exist_ok=False)
    limits = argparse.Namespace(active_ram=8, active_vram=500, gpu_c=85)
    guard = c.Guard(directory, limits, time.monotonic() + 90 * 60)
    corpus = bench.load_corpus()
    meta = {row['id']: row for row in corpus.build['requests']}
    target = bench.Target('http://127.0.0.1:8080', None)
    if not target.loopback:
        raise RuntimeError('The benchmark endpoint must use loopback')
    command = [str(BASALT/'bin/basalt.exe'), 'serve', str(model),
               '--python', str(PYTHON), '--host', '127.0.0.1', '--port', '8080',
               '--alias', 'inkling-2-mini', '--gpu', '0', '--parallel', '1',
               '--max-context', '65536', '--kv', 'fp16', '--spec', '1',
               '--vision', 'off', '--vram-reserve-mib', '4096']
    c.write(directory/'configuration.json', {
        'engine': 'basalt 0.6.0', 'command': command, 'model': model_name, 'model_sha256': model_hash,
        'corpus_sha256': corpus.sha256, 'sampling': bench.SAMPLING,
        'route_tail_skip': 'off', 'protocol': 'adapted Strata standard-v1',
        'notes': 'Uses the installed Strata fixture loader and scorer. Basalt owns the server.'})
    print('Checking local model and port availability', flush=True)
    from urllib.request import urlopen
    import socket
    with urlopen('http://127.0.0.1:11434/api/ps', timeout=5) as response:
        if json.load(response).get('models'):
            raise RuntimeError('Ollama has a loaded model')
    conflicting = {'strata-inkling.exe', 'strata-engine.exe', 'strata-hy4.exe', 'ollama_llama_server.exe', 'llama-server.exe', 'strata-gguf.exe'}
    if any((p.info['name'] or '').lower() in conflicting for p in psutil.process_iter(['name'])):
        raise RuntimeError('Another inference engine is active')
    with socket.socket() as sock:
        if sock.connect_ex(('127.0.0.1', 8080)) == 0:
            raise RuntimeError('Port 8080 is already in use')
    print('Checking for an existing Basalt process', flush=True)
    active = [p.pid for p in psutil.process_iter(['name'])
              if (p.info['name'] or '').lower() == 'basalt.exe']
    if active:
        raise RuntimeError(f'Another Basalt process is active: {active}')
    print('Sampling launch headroom', flush=True)
    before = c.sample()
    if before['gpu']['free_mib'] < 13000 or before['ram_available_gib'] < 25:
        raise RuntimeError(f'Insufficient launch headroom: {before}')
    c.write(directory/'preflight.json', before)
    env = c.child_env({})
    print('Starting the Basalt server', flush=True)
    with (directory/'engine.log').open('xb') as log:
        proc = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, cwd=str(BASALT),
                                env=env, creationflags=c.CREATE)
        try:
            with own_process_tree(proc):
                started = time.monotonic()
                while time.monotonic() - started < 600:
                    guard.check('load')
                    guard.check_engine_log()
                    if proc.poll() is not None:
                        raise RuntimeError(f'Basalt exited while loading: {proc.returncode}')
                    health = target.get('/health', timeout=3)
                    if health and health.get('service') == 'basalt' and health.get('loaded'):
                        if health.get('max_context') != 65536 or health.get('images'):
                            raise RuntimeError(f'Unexpected effective Basalt settings: {health}')
                        c.write(directory/'health.json', health)
                        break
                    time.sleep(1)
                else:
                    raise TimeoutError('Basalt server did not become ready')
                rows, extras = [], {}
                executor = ThreadPoolExecutor(max_workers=1)
                try:
                    for phase in ('warmup', 'performance', 'sanity'):
                        for spec in (item for item in corpus.specs if item['phase'] == phase):
                            print(spec['id'], flush=True)
                            future = executor.submit(bench.stream_chat, target, spec, 'inkling-2-mini',
                                                     timeout_s=1050)
                            while not future.done():
                                guard.check('inference')
                                guard.check_engine_log()
                                if proc.poll() is not None:
                                    raise RuntimeError('Basalt server stopped during inference')
                                time.sleep(.5)
                            raw = future.result()
                            record, evidence, extra = bench.record_of(spec, raw, meta[spec['id']])
                            rows.append(record)
                            extras[record['id']] = extra
                            c.write(directory/(spec['id']+'.json'), {'record': record, 'evidence': evidence,
                                                                      'extensions': extra})
                            print(record['status'], record['timings']['total_s'], flush=True)
                            if record['status'] == 'failed':
                                raise RuntimeError(f"Request failed: {record['id']} {record['error']}")
                    c.write(directory/'results.json', {
                        'protocol': 'adapted Strata standard-v1', 'corpus_sha256': corpus.sha256,
                        'quality': bench.quality_of(rows), 'requests': rows, 'extensions': extras,
                        'summaries': bench.summaries_of(rows, extras, 'performance', bench.PERFORMANCE_CASES, 1)})
                    frozen = c.read(CAMPAIGN/'corpus/corpus.json')
                    for case in frozen['cases']:
                        print('frozen', case['id'], flush=True)
                        body = c.body_for(case, frozen['system'], 'inkling-2-mini')
                        start = time.monotonic()
                        future = executor.submit(c.api, '/v1/chat/completions', body, 1050)
                        while not future.done():
                            guard.check('frozen-quality')
                            guard.check_engine_log()
                            if proc.poll() is not None:
                                raise RuntimeError('Basalt server stopped during frozen quality')
                            time.sleep(.5)
                        response = future.result()
                        result = c.assess(case, response, time.monotonic()-start, body['max_tokens'])
                        c.write(directory/'frozen'/f"{case['id']}.json", result)
                        print(result['status'], result['passed'], result['elapsed_s'], flush=True)
                except BaseException:
                    c.stop_owned(proc)
                    raise
                finally:
                    executor.shutdown(wait=True, cancel_futures=True)
                c.write(directory/'results.json', {
                    'protocol': 'adapted Strata standard-v1', 'corpus_sha256': corpus.sha256,
                    'quality': bench.quality_of(rows), 'requests': rows, 'extensions': extras,
                    'summaries': bench.summaries_of(rows, extras, 'performance', bench.PERFORMANCE_CASES, 1)})
        finally:
            c.stop_owned(proc)
            guard.paging.close()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--model', choices=tuple(MODELS), required=True)
    args = parser.parse_args()
    with c.campaign_lock(60):
        run(args.output, args.model)
