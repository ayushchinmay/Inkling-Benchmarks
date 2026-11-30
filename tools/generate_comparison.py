from pathlib import Path
import json
import statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path('E:/Softwares/LLM-Benchmark/Experiments/Inkling-0.1.71')
BASALT = Path('E:/Softwares/LLM-Benchmark/Experiments/Basalt-0.6.0/original-fp16-20261129-r3')
OLLAMA = Path('E:/Softwares/LLM-Benchmark/Experiments/Ollama-Inkling/original-gpu4b64-reserve3072-20261129')
DEST = Path(__file__).resolve().parents[1] / 'Basalt/figures'

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def strata(name):
    attempt = Path(read(ROOT / 'serving' / f'{name}.json')['attempt'])
    return read(attempt / 'standard-v1/results.json')['requests']

def main():
    sources = [
        ('Original\nStrata', strata('original-fp16-official'), '#aa4922'),
        ('Unbound\nStrata', strata('unbound-fp16-official'), '#6551a2'),
        ('Original\nBasalt', read(BASALT/'results.json')['requests'], '#176a7d'),
        ('Original\nOllama', [read(p)['record'] for p in sorted(OLLAMA.glob('performance-prompt-16k-r*.json'))], '#3b7850'),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.7), layout='constrained')
    for i, (label, records, color) in enumerate(sources):
        rows = [r for r in records if r['phase']=='performance' and r['case_id']=='prompt-16k']
        for ax, key, title in [(axes[0], 'ttft_s', 'First token (seconds, lower is better)'),
                               (axes[1], 'total_s', 'Total request (seconds, lower is better)')]:
            values = [r['timings'][key] for r in rows if isinstance(r['timings'].get(key), (float,int))]
            if not values:
                ax.text(i, 1, 'not\nreported', ha='center', va='bottom', fontsize=8)
                continue
            median = statistics.median(values)
            ax.bar(i, median, color=color)
            ax.errorbar(i, median, yerr=[[median-min(values)], [max(values)-median]],
                        fmt='none', color='#222222', capsize=3)
            ax.set_title(title)
            ax.grid(axis='y', alpha=.2)
            ax.set_axisbelow(True)
    for ax in axes:
        ax.set_xticks(range(len(sources)), [source[0] for source in sources], fontsize=8)
        ax.set_xlim(-.6, len(sources)-.4)
    fig.suptitle('13,775-token prompt · 512-token cap · medians and ranges of 3 runs',
                 fontweight='bold', fontsize=11)
    DEST.mkdir(parents=True, exist_ok=True)
    for ext in ('png','svg'):
        fig.savefig(DEST/f'first-comparison.{ext}', dpi=220)
    plt.close(fig)

if __name__ == '__main__':
    main()
