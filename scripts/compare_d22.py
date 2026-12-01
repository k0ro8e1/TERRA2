"""Paired comparison of D-22 (vw_d22_np) with audit-fixes + lord demand (vw_afd_np1 + vw_afd_np2), no plague."""
import pickle, numpy as np, warnings
warnings.filterwarnings("ignore")
def load(names):
    rs = []
    for n in names: rs += pickle.load(open(f"results/{n}.pkl", "rb"))["prior"]
    return rs
def med(x, a, b):
    x = np.asarray(x, float)[a:b]; x = x[np.isfinite(x)]; return float(np.median(x)) if x.size else np.nan
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d; return c-h, c+h
A = load(["vw_afd_np1", "vw_afd_np2"]); B = load(["vw_d22_np"])
def arr(rs):
    S = np.array([med(r["burn_yield_seed"], -10, None) if r.get("ok") else np.nan for r in rs])
    v = np.array([bool(r.get("viable")) for r in rs])
    ma = np.array([np.nanmean(np.asarray(r["marr_age"], float)[:50]) if r.get("ok") else np.nan for r in rs])
    mx = np.array([np.nanmax(np.asarray(r["marr_age"], float)) if r.get("ok") else np.nan for r in rs])
    ce = np.array([np.nanmean(np.asarray(r["celib_share"], float)[:50]) if r.get("ok") else np.nan for r in rs])
    return S, v, ma, mx, ce
SA, vA, maA, mxA, ceA = arr(A); SB, vB, maB, mxB, ceB = arr(B)
L = []; P = L.append
P(f"Errored: before {sum(not r.get('ok') for r in A)}, D-22 {sum(not r.get('ok') for r in B)}\n")
P("| | audit-fixes + lord demand | + D-22 |\n|---|---|---|")
for lab, wa, wb in (("All 600 draws", np.ones(len(A), bool), np.ones(len(B), bool)),
                    ("Settled yield:seed 2.9–4.5", (SA >= 2.9) & (SA <= 4.5), (SB >= 2.9) & (SB <= 4.5))):
    ka, na, kb, nb = int(vA[wa].sum()), int(wa.sum()), int(vB[wb].sum()), int(wb.sum())
    la, ha = wilson(ka, na); lb, hb = wilson(kb, nb)
    P(f"| Viable, {lab} | {ka}/{na} = {ka/na:.3f} ({la:.2f}–{ha:.2f}) | {kb}/{nb} = {kb/nb:.3f} ({lb:.2f}–{hb:.2f}) |")
P(f"| Flips (all draws): viable→non / non→viable | | {int((vA & ~vB).sum())} / {int((~vA & vB).sum())} |")
for lab, a, b in (("Marriage age, first 50 yr: median [5–95%]", maA, maB), ("Celibacy, first 50 yr: median [5–95%]", ceA, ceB)):
    f = lambda x: f"{np.nanmedian(x):.3g} [{np.nanquantile(x,.05):.3g}–{np.nanquantile(x,.95):.3g}]"
    P(f"| {lab} | {f(a)} | {f(b)} |")
P(f"| Draws with any yearly marriage age > 32 / > 40 | {np.nanmean(mxA > 32):.2f} / {np.nanmean(mxA > 40):.2f} | {np.nanmean(mxB > 32):.2f} / {np.nanmean(mxB > 40):.2f} |")
wb = (SB >= 2.9) & (SB <= 4.5)
P(f"| In-window failures: burn-in / run | | {int((wb & ~vB & np.array([np.nanmin(r['burn_pop'])/r['pop_start'] < 0.2 if r.get('ok') else True for r in B])).sum())} / "
  f"{int((wb & ~vB & np.array([np.nanmin(r['burn_pop'])/r['pop_start'] >= 0.2 if r.get('ok') else False for r in B])).sum())} |")
out = "\n".join(L); open("docs/results/D22_compare.md", "w").write(out); print(out)
