"""E2 extra analysis: viability share, failure phase, yield:seed bands, separators.
Reads merged raw results (never printed whole); writes analysis/E2/extra.md."""
import glob, json, math, os
import numpy as np

ROOT = "/home/claude/terra2/sweep-noplague"
spec = json.load(open(f"{ROOT}/specs/E2.json"))
factors = spec["factors"]
rows = []
for p in sorted(glob.glob(f"{ROOT}/runs/E2/results/*.jsonl")):
    for line in open(p):
        line = line.strip()
        if line:
            rows.append(json.loads(line))
# de-duplicate by run_id, preferring non-error
best = {}
for r in rows:
    if r["run_id"] not in best or (best[r["run_id"]].get("error") and not r.get("error")):
        best[r["run_id"]] = r
allr = list(best.values())
errs = [r for r in allr if r.get("error")]
ok = [r for r in allr if not r.get("error") and r.get("outputs")]
lhs = [r for r in ok if r.get("design") != "baseline"]


def g(r, k):
    v = r["outputs"].get(k)
    return float("nan") if v is None else float(v)


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


v = np.array([g(r, "viable") for r in lhs])
fp = np.array([g(r, "fail_phase") for r in lhs])
ys = np.array([g(r, "ys_settled") for r in lhs])
mr = np.array([g(r, "min_rel") for r in lhs])
yom = np.array([g(r, "year_of_min") for r in lhs])
ab = np.array([g(r, "aborted") for r in lhs])
n = len(lhs)
k = int((v == 1).sum())
p, lo, hi = wilson(k, n)
L = []
L.append("# E2 extra analysis\n")
L.append(f"- runs in results: {len(allr)} (errors {len(errs)}), LHS rows analysed: {n}")
if errs:
    L.append(f"- first error: {errs[0]['error'][:300]}")
base = [r for r in ok if r.get("design") == "baseline"]
if base:
    L.append(f"- baseline: viable={g(base[0],'viable')}, min_rel={g(base[0],'min_rel'):.3f}")
L.append(f"\n## Viability\n- viable share {k}/{n} = {p:.3f} (95% Wilson {lo:.3f}-{hi:.3f})")
ext = [r for r in errs if "pop0=0.0" in (r.get("error") or "") and r.get("design") != "baseline"]
other = len(errs) - len(ext)
if errs:
    k2, n2 = k, n + len(ext)
    p2, lo2, hi2 = wilson(k2, n2)
    L.append(f"- errors: {len(ext)} are burn-in extinction (pop0=0, model raises instead of returning); "
             f"{other} other. Counting extinctions as burn-in failures: {k2}/{n2} = {p2:.3f} "
             f"(95% Wilson {lo2:.3f}-{hi2:.3f})")
nf = int((v != 1).sum())
L.append(f"- failures: {nf}; burn-in (phase 1) {int((fp==1).sum())}, run (phase 2) {int((fp==2).sum())}, "
         f"ledger-only (phase 3) {int((fp==3).sum())}")
L.append(f"- aborted (model early stop): {int(np.nansum(ab))}; ys_settled NaN: {int(np.isnan(ys).sum())}")

L.append("\n## Viability by settled yield:seed band\n| band | n | viable | share | 95% CI | burn fails | run fails |\n|---|---|---|---|---|---|---|")
bands = [("<3", -np.inf, 3), ("3-4", 3, 4), ("4-5", 4, 5), ("5-6", 5, 6), (">=6", 6, np.inf)]
for name, a, b in bands:
    m = (ys >= a) & (ys < b)
    nn = int(m.sum()); kk = int((v[m] == 1).sum())
    pp, l2, h2 = wilson(kk, nn)
    L.append(f"| {name} | {nn} | {kk} | {pp:.2f} | {l2:.2f}-{h2:.2f} | {int((fp[m]==1).sum())} | {int((fp[m]==2).sum())} |")
m = np.isnan(ys)
if m.any():
    L.append(f"| NaN | {int(m.sum())} | {int((v[m]==1).sum())} | | | | |")

q = [0, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 1]
L.append("\n## min_rel quantiles\n" + ", ".join(f"q{int(x*100)}={np.nanquantile(mr,x):.3f}" for x in q))
f = v != 1
if f.any():
    L.append("\n## year_of_min (run index) for failures\n" + ", ".join(
        f"q{int(x*100)}={np.nanquantile(yom[f],x):.0f}" for x in [0, 0.25, 0.5, 0.75, 1]))
    rf = f & (fp == 2)
    if rf.any():
        L.append("run-phase failures only: " + ", ".join(
            f"q{int(x*100)}={np.nanquantile(yom[rf],x):.0f}" for x in [0, 0.25, 0.5, 0.75, 1]))

L.append("\n## Top 10 separators (viable vs non-viable)\n"
         "r_pb = point-biserial correlation with viable; dnorm = (mean_viable - mean_nonviable)/(high-low)\n\n"
         "| param | r_pb | dnorm | mean viable | mean non-viable |\n|---|---|---|---|---|")
stats = []
if 0 < k < n:
    for name, rg in factors.items():
        x = np.array([float(r["params"][name]) for r in lhs])
        if np.std(x) == 0:
            continue
        r = float(np.corrcoef(x, (v == 1).astype(float))[0, 1])
        mv, mn = x[v == 1].mean(), x[v != 1].mean()
        span = rg["high"] - rg["low"]
        stats.append((name, r, (mv - mn) / span if span else float("nan"), mv, mn))
    stats.sort(key=lambda s: -abs(s[1]))
    for s in stats[:10]:
        L.append(f"| {s[0]} | {s[1]:+.3f} | {s[2]:+.3f} | {s[3]:.4g} | {s[4]:.4g} |")
    L.append(f"\n(|r| > {1.96/math.sqrt(n):.3f} is nominally significant at 5% for n={n}; 178 params tested)")
else:
    L.append("(no contrast: all runs in one class)")
open(f"{ROOT}/analysis/E2/extra.md", "w").write("\n".join(L) + "\n")
print("wrote extra.md")
