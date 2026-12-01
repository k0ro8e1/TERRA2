"""Paired comparison of D-23 (vw_d23_np) with D-22 (vw_d22_np): the same 600 no-plague draws."""
import pickle, numpy as np, warnings
warnings.filterwarnings("ignore")
def load(n): return pickle.load(open(f"results/{n}.pkl", "rb"))["prior"]
def med(x, a, b):
    x = np.asarray(x, float)[a:b]; x = x[np.isfinite(x)]; return float(np.median(x)) if x.size else np.nan
def m50(r, k): return np.nanmean(np.asarray(r[k], float)[:50]) if r.get("ok") and k in r else np.nan
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d; return c-h, c+h
A, B = load("vw_d22_np"), load("vw_d23_np")
S = lambda rs: np.array([med(r["burn_yield_seed"], -10, None) if r.get("ok") else np.nan for r in rs])
V = lambda rs: np.array([bool(r.get("viable")) for r in rs])
SA, SB, vA, vB = S(A), S(B), V(A), V(B)
L = []; P = L.append
P("| | D-22 | D-23 |\n|---|---|---|")
for lab, wa, wb in (("all 600 draws", np.ones(len(A), bool), np.ones(len(B), bool)),
                    ("settled yield:seed 2.9–4.5", (SA >= 2.9) & (SA <= 4.5), (SB >= 2.9) & (SB <= 4.5))):
    ka, na, kb, nb = int(vA[wa].sum()), int(wa.sum()), int(vB[wb].sum()), int(wb.sum())
    (la, ha), (lb, hb) = wilson(ka, na), wilson(kb, nb)
    P(f"| Viable, {lab} | {ka}/{na} = {ka/na:.3f} ({la:.2f}–{ha:.2f}) | {kb}/{nb} = {kb/nb:.3f} ({lb:.2f}–{hb:.2f}) |")
P(f"| Flips: viable→non / non→viable | | {int((vA & ~vB).sum())} / {int((~vA & vB).sum())} |")
f = lambda x: f"{np.nanmedian(x):.3g} [{np.nanquantile(x,.05):.3g}–{np.nanquantile(x,.95):.3g}]" if np.isfinite(x).any() else "–"
for lab, k in (("Marriage age", "marr_age"), ("Never married (cohort)", "never_married"),
               ("Single adults 15+ (poll-tax-like)", "single_adults"), ("Celibates ÷ (celibates + married), stock", "celibacy"),
               ("Celibacy share of yearly decisions", "celib_share")):
    P(f"| {lab}, first 50 yr: median [5–95%] | {f(np.array([m50(r, k) for r in A]))} | {f(np.array([m50(r, k) for r in B]))} |")
out = "\n".join(L); open("docs/results/D23_compare.md", "w").write(out); print(out)
