"""Viability strictly within the 2.9-4.5 settled yield:seed window. argv: pkl names (pooled)."""
import pickle, sys, numpy as np
def med(x, a, b):
    x = np.asarray(x, float)[a:b]; x = x[np.isfinite(x)]
    return float(np.median(x)) if x.size else np.nan
def load(names):
    rs = []
    for n in names:
        D = pickle.load(open(f"results/{n}.pkl", "rb")); rs += D["prior"]
    return rs
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return c - h, c + h
def summary(names, label):
    rs = load(names); out = []
    ok = [r for r in rs if r.get("ok")]
    S = np.array([med(r["burn_yield_seed"], -10, None) for r in ok])
    Lt = np.array([med(r["yield_seed"], 300, None) for r in ok])
    v = np.array([bool(r["viable"]) for r in ok]); vs = np.array([bool(r.get("viable_start", r["viable"])) for r in ok])
    bmin = np.array([np.nanmin(r["burn_pop"]) / r["pop_start"] for r in ok])
    rmin = np.array([np.nanmin(np.asarray(r["pop"], float)) / r["pop0"] if r["pop0"] > 0 else 0 for r in ok])
    fin = np.array([np.asarray(r["pop"], float)[-1] / r["pop0"] if r["pop0"] > 0 else 0 for r in ok])
    out.append(f"### {label}: {len(rs)} draws ({len(rs)-len(ok)} errored, counted non-viable), all draws viable {v.sum()/len(rs):.3f}\n")
    for nm, w in (("settled ratio in 2.9–4.5", (S >= 2.9) & (S <= 4.5)),
                  ("settled AND years 300–600 ratio in 2.9–4.5", (S >= 2.9) & (S <= 4.5) & (Lt >= 2.9) & (Lt <= 4.5))):
        k, n = int(v[w].sum()), int(w.sum()); lo, hi = wilson(k, n)
        fb = int((w & ~v & (bmin < 0.2)).sum()); fr = int((w & ~v & (bmin >= 0.2)).sum())
        out.append(f"- **{nm}:** {k}/{n} viable = {k/n:.3f} (95% {lo:.2f}–{hi:.2f}); failures in burn-in {fb}, in run {fr}; "
                   f"median burn-in min {np.median(bmin[w]):.2f}, run min {np.median(rmin[w]):.2f}, final/t0 {np.median(fin[w]):.2f}")
    for a, b in ((2.9, 3.4), (3.4, 4.0), (4.0, 4.5)):
        w = (S >= a) & (S < b) if b < 4.5 else (S >= a) & (S <= b)
        out.append(f"  - {a}–{b}: {int(v[w].sum())}/{int(w.sum())} = {v[w].mean():.2f}")
    return "\n".join(out)
print(summary(sys.argv[1:], " + ".join(sys.argv[1:])))
