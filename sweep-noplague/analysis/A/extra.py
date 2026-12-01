"""Stage A extras: viability flips along Morris trajectories, and summary stats.
Usage: python3 extra.py  (reads runs/A/results/*.jsonl, writes analysis/A/flips.csv, extra.md)"""
import json, glob, csv, os, statistics as st
from collections import defaultdict, Counter
W = "/home/claude/terra2/sweep-noplague"
spec = json.load(open(f"{W}/specs/A.json"))
F = spec["factors"]
rows = {}
for fn in glob.glob(f"{W}/runs/A/results/*.jsonl"):
    for line in open(fn):
        r = json.loads(line); rows[r["run_id"]] = r
mor = [r for r in rows.values() if r["design"] == "morris"]
traj = defaultdict(list)
for r in mor:
    traj[r["meta"]["traj"]].append(r)
def lvl(f, v):
    lo, hi = F[f]["low"], F[f]["high"]; return (v - lo) / (hi - lo)
flips = []; nv = 0; n = 0; errs = 0; phases = Counter()
mins = []
for t, steps in sorted(traj.items()):
    steps.sort(key=lambda r: r["meta"]["step"])
    for r in steps:
        o = r.get("outputs") or {}
        if r.get("error") or "viable" not in o: errs += 1; continue
        n += 1; mins.append(o["min_rel"])
        if o["viable"] < 0.5: nv += 1; phases[o.get("fail_phase")] += 1
    for a, b in zip(steps, steps[1:]):
        oa, ob = a.get("outputs") or {}, b.get("outputs") or {}
        if "viable" not in oa or "viable" not in ob: continue
        if (oa["viable"] < 0.5) != (ob["viable"] < 0.5):
            f = b["meta"]["factor"]
            va, vb = a["params"][f], b["params"][f]
            flips.append(dict(traj=t, step=b["meta"]["step"], factor=f,
                from_val=round(va, 4), to_val=round(vb, 4),
                from_lvl=round(lvl(f, va), 3), to_lvl=round(lvl(f, vb), 3),
                to_viable=int(ob["viable"] >= 0.5),
                min_rel_from=round(oa["min_rel"], 3), min_rel_to=round(ob["min_rel"], 3),
                phase_nonviable=(ob if ob["viable"] < 0.5 else oa).get("fail_phase")))
with open(f"{W}/analysis/A/flips.csv", "w", newline="") as fh:
    if flips:
        w = csv.DictWriter(fh, fieldnames=list(flips[0])); w.writeheader(); w.writerows(flips)
base = rows.get("A-base", {}).get("outputs", {})
with open(f"{W}/analysis/A/extra.md", "w") as fh:
    fh.write(f"morris runs ok {n}, errors {errs}, non-viable {nv} ({nv/max(n,1):.1%})\n")
    fh.write(f"fail phases {dict(phases)}\n")
    if mins:
        q = st.quantiles(mins, n=10)
        fh.write(f"min_rel min {min(mins):.3f} p10 {q[0]:.3f} median {st.median(mins):.3f} p90 {q[-1]:.3f} max {max(mins):.3f}\n")
    fh.write(f"baseline min_rel {base.get('min_rel')} final_rel {base.get('final_rel')} ys_settled {base.get('ys_settled')} viable {base.get('viable')}\n")
    fh.write(f"flips {len(flips)}: by factor {dict(Counter(x['factor'] for x in flips))}\n")
print(open(f"{W}/analysis/A/extra.md").read())
