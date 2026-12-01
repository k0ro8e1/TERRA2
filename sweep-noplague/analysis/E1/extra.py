"""E1 extra analysis. Reads runs/E1/results/*.jsonl (by script only), writes analysis/E1/extra.md.
Errors of the form 'non-positive reference population ... pop0=0' are burn-in extinctions that the
wrapper raises instead of recording; they are reported separately and, in the 'adjusted' figures,
counted as non-viable burn-in failures (fail_phase=1, min_rel=0)."""
import glob, json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
spec = json.load(open(os.path.join(ROOT, "specs", "E1.json")))
F = spec["factors"]

rows = {}
for p in sorted(glob.glob(os.path.join(ROOT, "runs", "E1", "results", "*.jsonl"))):
    for l in open(p):
        r = json.loads(l)
        if r["run_id"] not in rows or rows[r["run_id"]].get("error"):
            rows[r["run_id"]] = r
base = rows.pop("E1-base", None)
ok = [r for r in rows.values() if not r.get("error")]
err = [r for r in rows.values() if r.get("error")]
ext = [r for r in err if "pop0=0" in r["error"]]
other = [r for r in err if r not in ext]


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


def g(r, k):
    v = r["outputs"].get(k)
    return float("nan") if v is None else float(v)


L = ["# E1 extra analysis", ""]
L.append(f"LHS samples with a record: {len(rows)} (completed {len(ok)}, errors {len(err)}: "
         f"{len(ext)} burn-in extinction pop0=0, {len(other)} other)")
if base:
    L.append(f"Baseline: {'error' if base.get('error') else 'viable=%s min_rel=%.3f' % (g(base,'viable'), g(base,'min_rel'))}")
for e in other[:3]:
    L.append(f"- other error {e['run_id']}: {e['error'][:200]}")
L.append("")

v = np.array([g(r, "viable") for r in ok])
fp = np.array([g(r, "fail_phase") for r in ok])
mr = np.array([g(r, "min_rel") for r in ok])
ys = np.array([g(r, "ys_settled") for r in ok])
yom = np.array([g(r, "year_of_min") for r in ok])
ab = np.array([g(r, "aborted") for r in ok])
k, n = int((v == 1).sum()), len(v)
p, lo, hi = wilson(k, n)
L.append(f"## Viability\n- completed runs: {k}/{n} viable = {p:.3f} (95% Wilson {lo:.3f}-{hi:.3f})")
p2, lo2, hi2 = wilson(k, n + len(ext))
L.append(f"- adjusted (pop0=0 errors counted non-viable): {k}/{n+len(ext)} = {p2:.3f} ({lo2:.3f}-{hi2:.3f})")
nf = int((v == 0).sum())
L.append(f"- failures among completed: {nf}; burn-in (phase 1) {int((fp==1).sum())}, run (phase 2) "
         f"{int((fp==2).sum())}, ledger-only (3) {int((fp==3).sum())}; plus {len(ext)} burn-in extinctions (errors)")
L.append(f"- aborted (model early stop) among completed: {int(np.nansum(ab))}")
L.append("")

L.append("## Viability by settled yield:seed band (completed runs)\n\n| band | n | viable | share |\n|---|---|---|---|")
for lab, a, b in [("<3", -1e9, 3), ("3-4", 3, 4), ("4-5", 4, 5), ("5-6", 5, 6), (">=6", 6, 1e9)]:
    m = (ys >= a) & (ys < b)
    nn = int(m.sum()); kk = int((v[m] == 1).sum())
    L.append(f"| {lab} | {nn} | {kk} | {kk/nn:.2f} |" if nn else f"| {lab} | 0 | 0 | - |")
L.append(f"| NaN | {int(np.isnan(ys).sum())} | {int((v[np.isnan(ys)]==1).sum())} | |")
L.append("")

q = [0, .05, .1, .25, .5, .75, .9, .95, 1]
L.append("## min_rel quantiles (completed)\n- " + ", ".join(f"q{int(x*100)}={np.nanquantile(mr,x):.3f}" for x in q))
fm = v == 0
if fm.any():
    L.append("## year_of_min for failures (run-year index)\n- " +
             ", ".join(f"q{int(x*100)}={np.nanquantile(yom[fm],x):.0f}" for x in q))
    run_f = fm & (fp == 2)
    if run_f.any():
        L.append("- run-phase failures only: " + ", ".join(f"q{int(x*100)}={np.nanquantile(yom[run_f],x):.0f}" for x in q))
L.append("")

# separators: use all LHS samples, pop0=0 errors as non-viable
allr = ok + ext
y = np.array([g(r, "viable") if not r.get("error") else 0.0 for r in allr])
res = []
for f, rg in F.items():
    x = np.array([float(r["params"].get(f, np.nan)) for r in allr])
    xn = (x - rg["low"]) / (rg["high"] - rg["low"])
    if np.nanstd(xn) == 0 or y.std() == 0:
        continue
    rpb = float(np.corrcoef(xn, y)[0, 1])
    dm = float(np.nanmean(xn[y == 1]) - np.nanmean(xn[y == 0]))
    res.append((abs(rpb), f, rpb, dm))
res.sort(reverse=True)
L.append(f"## Top 10 separators (viable vs non-viable, n={len(allr)}, pop0=0 errors as non-viable)\n"
         f"|factor|r_pb|mean_norm(viable)-mean_norm(nonviable)|\n|---|---|---|")
for _, f, rpb, dm in res[:10]:
    L.append(f"| {f} | {rpb:+.3f} | {dm:+.3f} |")
L.append(f"\n(|r_pb| above ~{1.96/math.sqrt(max(len(allr),1)):.3f} is nominally significant at 5%; 178 factors tested.)")
open(os.path.join(HERE, "extra.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
