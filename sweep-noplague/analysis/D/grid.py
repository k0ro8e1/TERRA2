"""Stage D grid: min_rel / viable share by mig_resp x Y_max_q3, plus threshold (min_rel=0.2)."""
import json, collections, sys
import numpy as np
base='/home/claude/terra2/sweep-noplague/'
RUN=sys.argv[1] if len(sys.argv)>1 else 'runs/D/results'
OUT=sys.argv[2] if len(sys.argv)>2 else 'analysis/D/grid.md'
rows=[json.loads(l) for l in open(base+RUN)]
fac=json.load(open(base+'factors.json'))
cells=collections.defaultdict(list); errs=0
for r in rows:
    if r.get('error'): errs+=1; continue
    p=r['params']; o=r['outputs']
    cells[(round(p['Y_max_q3'],3),round(p['mig_resp'],4))].append(o)
out=[f"runs={len(rows)} errors={errs}", "",
     "| Y_max_q3 | mig_resp | n | min_rel mean | min/max | viable share | town_share_mean | fail_phase |",
     "|---|---|---|---|---|---|---|---|"]
thr={}
for y in sorted({k[0] for k in cells}):
    ms=sorted(m for (yy,m) in cells if yy==y); mr=[]
    for m in ms:
        os_=cells[(y,m)]; v=[o['min_rel'] for o in os_]
        mr.append(np.mean(v))
        out.append(f"| {y:g} | {m:g} | {len(os_)} | {np.mean(v):.3f} | {min(v):.3f}/{max(v):.3f} | "
                   f"{np.mean([o['viable'] for o in os_]):.2f} | {np.mean([o['town_share_mean'] for o in os_]):.3f} | "
                   f"{','.join(str(o['fail_phase']) for o in os_)} |")
    t=None
    for i in range(len(ms)-1):
        a,b=mr[i]-0.2,mr[i+1]-0.2
        if a>=0>b: t=ms[i]+(ms[i+1]-ms[i])*a/(a-b); break
    thr[y]=t if t is not None else (f"<{ms[0]:g}" if mr[0]<0.2 else f">{ms[-1]:g}")
out+=["","Threshold mig_resp at min_rel=0.2 (linear interp on seed means, first downward crossing):"]
for y,t in thr.items(): out.append(f"  Y_max_q3={y:g}: {t if isinstance(t,str) else round(t,4)}")
f=fac['mig_resp']; c=(f['low']+f['high'])/2
out.append(f"mig_resp register: low={f['low']} high={f['high']} centre={c:g}; Y_max_q3 register {fac['Y_max_q3']}")
for y,t in thr.items():
    if not isinstance(t,str): out.append(f"  Y={y:g}: threshold at {(t-f['low'])/(f['high']-f['low']):.0%} of register range")
s="\n".join(out); print(s); open(base+OUT,'w').write(s+"\n")
