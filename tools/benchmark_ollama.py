"""Run the installed Strata standard-v1 fixtures against one local Ollama model."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, ProxyHandler, build_opener

STRATA = Path(os.environ.get('STRATA_TERMINAL', str(Path(os.environ['LOCALAPPDATA']) / 'Strata/terminal/current')))
CAMPAIGN = Path(os.environ.get('INKLING_CAMPAIGN', 'E:/Softwares/LLM-Benchmark/Experiments/Inkling-0.1.71'))
sys.path[:0] = [str(STRATA), str(CAMPAIGN / 'scripts')]
import campaign as c
from owned_process import own_process_tree
from strata_cli import bench_standard as bench

MODELS = {
    'original': ('inkling-original-benchmark:gpu4b64', 'cbdf3fa9dc50a4124977980f37da4f1fa764b0cfe800d275cd43d26ce2a81af4'),
    'unbound': ('inkling-unbound-v3-benchmark:gpu4b64', '62a9b083b6a2ed71576b8d3c7969e7fe980900a3d1cf12058adba69fbb878977'),
}
HOST = 'http://127.0.0.1:11435'
LOCAL = build_opener(ProxyHandler({}))

def api(path, body=None, timeout=30):
    req = Request(HOST + path, data=None if body is None else json.dumps(body).encode('utf-8'),
                  headers={'Content-Type': 'application/json'})
    with LOCAL.open(req, timeout=timeout) as response:
        return json.load(response)

def run(directory, selection):
    name, digest = MODELS[selection]
    directory.mkdir(parents=True, exist_ok=False)
    limits = argparse.Namespace(active_ram=8, active_vram=500, gpu_c=85)
    guard = c.Guard(directory, limits, time.monotonic() + 100 * 60)
    corpus = bench.load_corpus()
    metadata = {row['id']: row for row in corpus.build['requests']}
    target = bench.Target(HOST, None)
    if not target.loopback:
        raise RuntimeError('The endpoint must use loopback')
    c.wait_model_idle()
    before = c.sample()
    if before['gpu']['free_mib'] < 13000 or before['ram_available_gib'] < 39:
        raise RuntimeError(f'Insufficient launch headroom: {before}')
    c.write(directory/'preflight.json', before)
    c.write(directory/'configuration.json', {'engine':'ollama', 'model': name, 'model_sha256': digest,
        'context':65536, 'gpu_layers':4, 'prompt_batch':64,
        'gpu_overhead_bytes':3221225472, 'fit_target_mib':3072,
        'corpus_sha256':corpus.sha256, 'sampling':bench.SAMPLING,
        'protocol':'adapted Strata standard-v1', 'notes':'Preload requested with num_ctx 65536.'})
    env = {k:v for k,v in c.child_env({}).items() if not k.upper().startswith(('OLLAMA_', 'LLAMA_'))}
    env.update({'OLLAMA_HOST':'127.0.0.1:11435', 'OLLAMA_MODELS':'D:/Ollama/Models',
                'OLLAMA_GPU_OVERHEAD':'3221225472', 'LLAMA_ARG_FIT_TARGET':'3072',
                'OLLAMA_NOPRUNE':'true', 'OLLAMA_NO_CLOUD':'true', 'OLLAMA_NUM_PARALLEL':'1',
                'OLLAMA_MAX_LOADED_MODELS':'1'})
    log = (directory/'ollama-server.log').open('xb')
    server = subprocess.Popen(['ollama','serve'], stdout=log, stderr=subprocess.STDOUT,
                              env=env, creationflags=c.CREATE)
    executor = ThreadPoolExecutor(max_workers=1)
    try:
        with own_process_tree(server):
            started = time.monotonic()
            while time.monotonic()-started < 60:
                if server.poll() is not None:
                    raise RuntimeError(f'Ollama benchmark server exited: {server.returncode}')
                try:
                    api('/api/ps', timeout=2)
                    break
                except OSError:
                    time.sleep(.5)
            else:
                raise TimeoutError('Dedicated Ollama benchmark server did not become ready')
            print('Loading', name, flush=True)
            future = executor.submit(api, '/api/generate',
                                     {'model':name,'stream':False,'keep_alive':'30m',
                                      'options':{'num_ctx':65536,'num_gpu':4,'num_batch':64}}, 600)
            while not future.done():
                guard.check('load')
                time.sleep(.5)
            future.result()
            active = api('/api/ps').get('models', [])
            if len(active) != 1 or active[0].get('name') != name or active[0].get('context_length') != 65536:
                raise RuntimeError(f'Unexpected Ollama model state: {active}')
            c.write(directory/'ollama-ps.json', active)
            rows, extras = [], {}
            for phase in ('warmup', 'performance', 'sanity'):
                for spec in (item for item in corpus.specs if item['phase'] == phase):
                    print(spec['id'], flush=True)
                    future = executor.submit(bench.stream_chat, target, spec, name, timeout_s=1050)
                    while not future.done():
                        guard.check('inference')
                        time.sleep(.5)
                    raw = future.result()
                    record, evidence, extra = bench.record_of(spec, raw, metadata[spec['id']])
                    rows.append(record)
                    extras[record['id']] = extra
                    c.write(directory/(spec['id']+'.json'), {'record':record,'evidence':evidence,'extensions':extra})
                    print(record['status'], record['timings']['total_s'], flush=True)
                    if record['status'] == 'failed':
                        raise RuntimeError(f"Request failed: {record['id']} {record['error']}")
            c.write(directory/'results.json', {'protocol':'adapted Strata standard-v1', 'corpus_sha256':corpus.sha256,
                'quality':bench.quality_of(rows), 'requests':rows, 'extensions':extras,
                'summaries':bench.summaries_of(rows, extras, 'performance', bench.PERFORMANCE_CASES, 1)})
            frozen = c.read(CAMPAIGN/'corpus/corpus.json')
            for case in frozen['cases']:
                print('frozen', case['id'], flush=True)
                body = c.body_for(case, frozen['system'], name)
                started = time.monotonic()
                future = executor.submit(api, '/v1/chat/completions', body, 1050)
                while not future.done():
                    guard.check('frozen-quality')
                    time.sleep(.5)
                response = future.result()
                result = c.assess(case, response, time.monotonic()-started, body['max_tokens'])
                c.write(directory/'frozen'/f"{case['id']}.json", result)
                print(result['status'], result['passed'], result['elapsed_s'], flush=True)
    except Exception as exc:
        c.write(directory/'failure.json', {'type':type(exc).__name__, 'message':str(exc), **c.stamp()})
        raise
    finally:
        try:
            c.stop_owned(server)
        finally:
            executor.shutdown(wait=True, cancel_futures=True)
            guard.paging.close()
            log.close()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--model', choices=tuple(MODELS), required=True)
    args = parser.parse_args()
    with c.campaign_lock(60):
        run(args.output,args.model)
