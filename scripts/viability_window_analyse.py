"""Analyse viability-window: survival against the settled yield:seed ratio, threshold, upper side, convergence."""
import pathlib, pickle, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.register import build_stage1a  # noqa: E402

RES = pathlib.Path(__file__).resolve().parents[1] / "results"
NAME = sys.argv[1] if len(sys.argv) > 1 else "viability_window"
D = pickle.load((RES / f"{NAME}.pkl").open("rb"))
R = build_stage1a()
rs = [r for r in D["prior"] if r.get("ok")]
draws = D["draws"]
lines = []
P = lambda *a: lines.append(" ".join(str(x) for x in a))


def med(x, a, b):
    x = np.asarray(x, float)[a:b]
    x = x[np.isfinite(x)]
    return float(np.median(x)) if x.size else np.nan


settled = np.array([med(r["burn_yield_seed"], -10, None) for r in rs])
start = np.array([med(r["burn_yield_seed"], 0, 5) for r in rs])
late = np.array([med(r["yield_seed"], 300, None) for r in rs])
surv = np.array([float(np.nanmin(r["burn_pop"]) / r["pop_start"]) if np.size(r["burn_pop"]) else np.nan for r in rs])
v = np.array([r["viable"] for r in rs])
v0 = np.array([r["viable_t0"] for r in rs])
P(f"Runs: {len(rs)} prior draws (failed: {len(D['prior']) - len(rs)}). Viable from burn-in start: {v.mean():.2f}; "
  f"by the look-1 rule (from t0): {v0.mean():.2f}.")
cen = [r for r in D["centre"] if r.get("ok")]
P(f"Centre values, 10 seeds: viable {np.mean([r['viable'] for r in cen]):.2f}; settled ratio "
  f"{np.median([med(r['burn_yield_seed'], -10, None) for r in cen]):.2f}; late ratio "
  f"{np.nanmedian([med(r['yield_seed'], 300, None) for r in cen]):.2f}.")
P("")
P("| Settled yield:seed (end of burn-in) | Draws | Viable | Median lowest pop in burn-in / start |")
P("|---|---|---|---|")
edges = [0, 1.5, 2.0, 2.5, 2.9, 3.4, 4.0, 4.5, 6.0, np.inf]
for a, b in zip(edges[:-1], edges[1:]):
    m = (settled >= a) & (settled < b)
    lab = f"{a:g}–{b:g}" if np.isfinite(b) else f"≥ {a:g}"
    P(f"| {lab} | {int(m.sum())} | {v[m].mean():.2f} | {np.nanmedian(surv[m]):.2f} |" if m.any() else f"| {lab} | 0 | – | – |")
nan = ~np.isfinite(settled)
P(f"| no harvest at end of burn-in | {int(nan.sum())} | {v[nan].mean() if nan.any() else float('nan'):.2f} | – |")
# threshold: logistic fit of viability on settled ratio
ok = np.isfinite(settled)
x, y = np.clip(settled[ok], 0, 10), v[ok].astype(float)
w = np.zeros(2)
for _ in range(2000):
    z = 1 / (1 + np.exp(-(w[0] + w[1] * x)))
    g = np.array([(y - z).sum(), ((y - z) * x).sum()]) / x.size
    w += 0.5 * g
thr = -w[0] / w[1] if w[1] != 0 else np.nan
P("")
P(f"Logistic fit, viability on settled ratio: 50% viable at ratio ≈ {thr:.2f} (slope {w[1]:.2f}).")
# convergence of viable runs
vv = v & np.isfinite(late)
P("")
P(f"Viable runs ({int(vv.sum())}): ratio at burn-in start {np.nanmedian(start[vv]):.2f}, end of burn-in "
  f"{np.nanmedian(settled[vv]):.2f}, years 300–600 {np.nanmedian(late[vv]):.2f}.")
P(f"  Share of viable runs with late ratio inside 2.9–4.5: {np.mean((late[vv] >= 2.9) & (late[vv] <= 4.5)):.2f}; "
  f"below 2.9: {np.mean(late[vv] < 2.9):.2f}; above 4.5: {np.mean(late[vv] > 4.5):.2f}.")
up = vv & (start > 4.5)
if up.any():
    P(f"  Viable runs starting above 4.5 ({int(up.sum())}): start {np.nanmedian(start[up]):.2f} → late "
      f"{np.nanmedian(late[up]):.2f}; share that drifted down: {np.mean(late[up] < start[up]):.2f}.")
# which parameters separate viable from non-viable
names = sorted(draws[0])
seeds = [r["job"]["seed"] for r in rs]
X = np.array([[draws[s][n] for n in names] for s in seeds])
sd = X.std(0)
smd = np.where(sd > 0, (X[v].mean(0) - X[~v].mean(0)) / np.where(sd > 0, sd, 1), 0)
order = np.argsort(-np.abs(smd))[:10]
P("")
P("| Parameter | Grade | Viable mean | Non-viable mean | Standardised difference | Prior range |")
P("|---|---|---|---|---|---|")
for j in order:
    q = R.get(names[j])
    P(f"| {names[j]} | {q.cls} {q.conf or ''} | {X[v, j].mean():.3g} | {X[~v, j].mean():.3g} | {smd[j]:+.2f} | {q.lo:g}–{q.hi:g} |")
(RES / f"{NAME}.md").write_text("\n".join(lines))
print("\n".join(lines))
