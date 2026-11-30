from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]
with (root/'data/prefix-cache.csv').open(encoding='utf8',newline='') as source: rows=list(csv.DictReader(source))
fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
for name,color in [('Cold','#c75a1e'),('Warm','#007f86'),('Follow-up','#6851a2')]:
 vals=[x for x in rows if x['scenario']==name]
 ax.plot([int(x['input_tokens'])/1000 for x in vals],[float(x['first_token_seconds']) for x in vals],marker='o',label=name,color=color)
ax.set_title('Strata Unbound: prefix cache latency',fontsize=14,weight='bold',loc='left');ax.set_xlabel('Actual input tokens (thousands)');ax.set_ylabel('Seconds to first token · lower is better');ax.set_ylim(0,430);ax.grid(alpha=.2);ax.legend(frameon=False)
fig.savefig(root/'Strata/figures/prefix_cache_unbound-fp16-prefix-20261129-004647-238252.png',dpi=170)
