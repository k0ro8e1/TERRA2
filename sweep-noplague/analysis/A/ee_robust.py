# Median |EE| and max |EE| per factor for min_rel (robustness of mu* to single outliers)
import json,glob,statistics as st
from collections import defaultdict
W="/home/claude/terra2/sweep-noplague"
R=[json.loads(l) for f in glob.glob(f"{W}/runs/A/results/*.jsonl") for l in open(f)]
T=defaultdict(list)
for r in R:
    if r["design"]=="morris": T[r["meta"]["traj"]].append(r)
E=defaultdict(list)
for s in T.values():
    s.sort(key=lambda r:r["meta"]["step"])
    for a,b in zip(s,s[1:]):
        E[b["meta"]["factor"]].append((b["outputs"]["min_rel"]-a["outputs"]["min_rel"])/b["meta"]["delta"])
for f,e in sorted(E.items(),key=lambda x:-st.median(map(abs,x[1]))):
    print(f"{f:22s} med|EE| {st.median(map(abs,e)):.3f} max|EE| {max(map(abs,e)):.3f} n={len(e)}")
