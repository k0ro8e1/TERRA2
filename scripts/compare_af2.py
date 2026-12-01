"""D-25 (af-2) results: the same 600 no-plague draws as D-23 (vw_d23_np), run as two halves of 300."""
import pickle, numpy as np, warnings
warnings.filterwarnings("ignore")
def med(x, a, b):
    x = np.asarray(x, float)[a:b]; x = x[np.isfinite(x)]; return float(np.median(x)) if x.size else np.nan
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d; return c-h, c+h
A = pickle.load(open("results/vw_d23_np.pkl", "rb"))["prior"]
Da, Db = (pickle.load(open(f"results/vw_af2_{h}.pkl", "rb")) for h in "ab")
B, C = Da["prior"] + Db["prior"], Da["centre"] + Db["centre"]
S = lambda rs: np.array([med(r["burn_yield_seed"], -10, None) if r.get("ok") else np.nan for r in rs])
V = lambda rs: np.array([bool(r.get("viable")) for r in rs])
bm = lambda rs: np.array([np.nanmin(r["burn_pop"]) / r["pop_start"] if r.get("ok") else np.nan for r in rs])
m50 = lambda rs, k: np.array([np.nanmean(np.asarray(r[k], float)[:50]) if r.get("ok") and k in r else np.nan for r in rs])
def share(v, w):
    k, n = int(v[w].sum()), int(w.sum()); lo, hi = wilson(k, n); return f"{k}/{n} = {k/n:.3f} ({lo:.2f}–{hi:.2f})"
f = lambda x: f"{np.nanmedian(x):.3g} [{np.nanquantile(x,.05):.3g}–{np.nanquantile(x,.95):.3g}]" if np.isfinite(x).any() else "–"
win = lambda s: (s >= 2.9) & (s <= 4.5)
SA, SB, vA, vB = S(A), S(B), V(A), V(B)
L = ["| | D-23 | D-25 |", "|---|---|---|",
     f"| Viable, all 600 draws | {share(vA, np.ones(len(A), bool))} | {share(vB, np.ones(len(B), bool))} |",
     f"| Viable, settled yield:seed 2.9–4.5 | {share(vA, win(SA))} | {share(vB, win(SB))} |",
     f"| Flips: viable→non / non→viable | | {int((vA & ~vB).sum())} / {int((~vA & vB).sum())} |",
     f"| Burn-in low ÷ start, median [5–95%] | {f(bm(A))} | {f(bm(B))} |",
     f"| Marriage age, first 50 yr | {f(m50(A,'marr_age'))} | {f(m50(B,'marr_age'))} |",
     f"| Never married, first 50 yr | – | {f(m50(B,'never_married'))} |",
     f"| Single adults 15+, first 50 yr | – | {f(m50(B,'single_adults'))} |"]
fails = np.flatnonzero(win(SB) & ~vB)
L.append(f"\nIn-window failures: {fails.size}; burn-in {int((bm(B)[fails] < 0.2).sum())}, run {int((bm(B)[fails] >= 0.2).sum())}; "
         f"settled yield:seed {np.round(np.sort(SB[fails]), 2).tolist()}")
L.append(f"Centre, 10 seeds: viable {sum(bool(r['viable']) for r in C)}/10; marriage age "
         f"{np.round([np.nanmean(np.asarray(r['marr_age'], float)[:50]) for r in C], 1).tolist()}; never married "
         f"{np.round([np.nanmean(np.asarray(r['never_married'], float)[:50]) for r in C], 3).tolist()}")
out = "\n".join(L); open("docs/results/AF2_compare.md", "w").write(out); print(out)
