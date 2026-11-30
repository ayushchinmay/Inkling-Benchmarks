from pathlib import Path
import csv, statistics
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
R=Path(__file__).resolve().parents[1]; D=R/'data'; O=R/'figures';O.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.titleweight':'bold','savefig.facecolor':'white'})
rows=list(csv.DictReader((D/'original-engine-performance.csv').open(encoding='utf-8-sig')))
native=list(csv.DictReader((D/'benchmark_summary.csv').open(encoding='utf-8-sig')))
qual={r['condition']:r for r in csv.DictReader((D/'quality_totals.csv').open(encoding='utf-8-sig'))}
colors={'Basalt':'#007f86','Strata':'#c75a1e','Ollama':'#6851a2'}
def save(f,n): f.savefig(O/n,dpi=155,bbox_inches='tight');plt.close(f)
def title(ax,t,subtitle): ax.set_title(t,loc='left',fontsize=15,pad=28);ax.text(0,1.035,subtitle,transform=ax.transAxes,fontsize=9,color='#4d5660')
fig,ax=plt.subplots(figsize=(10,5.6),layout='constrained')
for i,eng in enumerate(colors):
 for j,case in enumerate(['prompt-4k','prompt-16k']):
  v=[float(x['total_seconds']) for x in rows if x['engine']==eng and x['case']==case];m=statistics.median(v);x=j*4+i
  ax.bar(x,m,color=colors[eng],width=.73,label=eng if j==0 else None);ax.errorbar(x,m,yerr=[[m-min(v)],[max(v)-m]],fmt='none',ecolor='#333',capsize=4);ax.annotate(f'{m:.1f} s',(x,m),xytext=(0,8),textcoords='offset points',ha='center',fontsize=10)
title(ax,'End-to-end request time','Original Inkling · 3 runs per condition · bars median, whiskers range · 512-token cap');ax.set_ylim(0,760);ax.set_ylabel('Seconds · lower is better');ax.set_xticks([1,5],['3,423 input tokens','13,775 input tokens']);ax.legend(ncol=3,loc='upper left',frameon=False);ax.grid(axis='y',alpha=.2,which='major');ax.set_axisbelow(True);save(fig,'01-engine-latency.png')
fig,axes=plt.subplots(1,2,figsize=(11,5),layout='constrained')
for ax,metric,t in zip(axes,['prefill_tokens_per_second','decode_tokens_per_second'],['Prompt processing','Token generation']):
 for i,eng in enumerate(colors):
  v=[float(x[metric]) for x in rows if x['engine']==eng and x['case']=='prompt-16k'];m=statistics.median(v);ax.barh(i,m,color=colors[eng]);ax.text(m*1.06,i,f'{m:,.1f}',va='center',fontsize=10)
 ax.set_yticks(range(3),list(colors));ax.invert_yaxis();ax.set_xscale('log');ax.set_xlim(.8,12000);ax.set_xlabel('Tokens / second · higher is better (log scale)');ax.set_title(t,loc='left',fontsize=13);ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
fig.suptitle('Engine throughput at 13,775 input tokens',fontsize=15,fontweight='bold');save(fig,'02-engine-throughput.png')
fig,axes=plt.subplots(1,2,figsize=(11,4.9),layout='constrained')
for ax,field,ttl in zip(axes,['prefill_tps','decode_tps'],['Prompt processing','Token generation']):
 for kv,color in [('fp16','#007f86'),('fp8','#c75a1e'),('k8v8','#6851a2'),('k8v4','#bb4262')]:
  data=[r for r in native if r['id'].startswith('unbound-'+kv+'-') and r['mode']=='native' and r['status']=='completed' and r['prompt_tokens'] and r[field]];data.sort(key=lambda x:float(x['prompt_tokens']))
  if data:ax.plot([int(r['prompt_tokens'])/1024 for r in data],[float(r[field]) for r in data],marker='o',markersize=4,label=kv.upper(),color=color)
 ax.set_title(ttl,loc='left',fontsize=13);ax.set_xlabel('Prompt length · thousands of tokens (Ki)');ax.set_ylabel('Tokens / second · higher is better');ax.grid(alpha=.22);ax.set_ylim(bottom=0)
axes[0].legend(frameon=False,ncol=2,fontsize=9);fig.suptitle('Strata Unbound: context and KV format',fontsize=15,fontweight='bold');save(fig,'03-context-kv.png')
fig,ax=plt.subplots(figsize=(10,5.2),layout='constrained')
labels=['Original\nStrata','Unbound\nStrata','Original\nBasalt','Unbound FP8\nStrata','Unbound K8V8\nStrata','Unbound K8V4\nStrata']
quality_rows=list(csv.DictReader((D/'frozen-quality.csv').open(encoding='utf8'))); passed=[int(r['passed']) for r in quality_rows];failed=[int(r['failed']) for r in quality_rows];invalid=[int(r['invalid']) for r in quality_rows];x=np.arange(len(labels))
ax.barh(x,passed,label='Passed',color='#007f86');ax.barh(x,failed,left=passed,label='Failed',color='#d36a34');ax.barh(x,invalid,left=np.array(passed)+failed,label='Timeout / invalid',color='#9a88bd')
for i,(p,f,z) in enumerate(zip(passed,failed,invalid)):ax.text(15.25,i,f'{p}/15'+(' · 1 timeout' if z else ''),va='center',fontsize=10)
ax.set_yticks(x,labels);ax.invert_yaxis();ax.set_xlim(0,19);ax.set_xlabel('Frozen cases · 15 requested');ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.18),frameon=False,fontsize=9);title(ax,'Frozen quality checks','Small synthetic task set · different models and formats · Ollama not completed');save(fig,'04-quality.png')
fig,axes=plt.subplots(1,2,figsize=(10,4.8),layout='constrained');chosen=[next(r for r in native if r['id']==name and r['status']=='completed') for name in ['unbound-fp16-49152-r1','fp16-auto-6.5-chunk-256-49152-r1']]; vals=[[float(r[k]) for r in chosen] for k in ['prefill_tps','decode_tps']];names=['FP16 host KV\nreference','Automatic KV\nfaster candidate']
for ax,v,t in zip(axes,vals,['Prompt processing','Token generation']):
 y=np.arange(2);ax.barh(y,v,color=['#007f86','#c75a1e']);ax.set_yticks(y,names);ax.invert_yaxis();ax.set_xlim(0,max(v)*1.35)
 for i,n in enumerate(v):ax.text(n+max(v)*.03,i,str(n),va='center')
 ax.set_title(t,loc='left',fontsize=12);ax.set_xlabel('Tokens / second · higher is better');ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
fig.suptitle('Strata Unbound at 49,152 tokens',fontsize=15,fontweight='bold');save(fig,'05-quality-speed-tradeoff.png')
print('wrote five charts')
