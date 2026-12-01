"""Compare audit-fixes (vw_audit) with audit-fixes + D-21 (vw_af_demand): same 300 draws, same seeds."""
import pickle, sys, numpy as np
A = pickle.load(open('results/vw_audit.pkl', 'rb')); B = pickle.load(open('results/vw_af_demand.pkl', 'rb'))
def stats(D, key):
    out = []
    for r in D[key]:
        if not r.get('ok'): out.append(dict(v=False, err=True)); continue
        pop = np.asarray(r['pop'], float); pl = np.asarray(r['plague'], float)
        hit = np.flatnonzero(pl > 0); py = int(hit[0]) if hit.size else None
        d = dict(v=r['viable'])
        if py and py > 5 and r['viable']:
            pre = pop[py - 1]; post = pop[py:]
            d['trough'] = post.min() / pre
            d['rec300'] = pop[min(py + 300, len(pop) - 1)] / pre
            w = np.asarray(r['wage_real'], float)
            d['wrise'] = np.nanmean(w[py + 5:py + 30]) / np.nanmean(w[max(py - 25, 0):py])
            ma = np.asarray(r['marr_age'], float)
            d['ma_pre'] = np.nanmean(ma[max(py - 25, 0):py]); d['ma_post'] = np.nanmean(ma[py + 5:py + 30])
            ra = np.asarray(r['rent_acre'], float)
            d['rent_pre'] = np.nanmean(ra[max(py - 25, 0):py]); d['rent_post'] = np.nanmean(ra[py + 5:py + 30])
            d['celib'] = np.nanmean(np.asarray(r['celib_share'], float)[max(py - 25, 0):py])
        d['withholds'] = float(np.nansum(r['withholds'])); d['flights'] = float(np.nansum(r['flights']))
        out.append(d)
    return out
L = []
P = lambda *a: L.append(" ".join(str(x) for x in a))
for key in ('prior', 'centre'):
    a, b = stats(A, key), stats(B, key)
    va = np.array([bool(x['v']) for x in a]); vb = np.array([bool(x['v']) for x in b])
    P(f"\n### {key} (n={len(a)})\n")
    P(f"Viable: audit-fixes {va.mean():.3f}, + D-21 {vb.mean():.3f}; flips viable->non {int((va & ~vb).sum())}, non->viable {int((~va & vb).sum())}\n")
    P("| Metric (viable runs, median [IQR]) | audit-fixes | + D-21 |\n|---|---|---|")
    for m in ('trough', 'rec300', 'wrise', 'ma_pre', 'ma_post', 'celib', 'rent_pre', 'rent_post', 'withholds', 'flights'):
        def q(s):
            x = np.array([d[m] for d in s if m in d and np.isfinite(d[m])])
            return f"{np.median(x):.3g} [{np.quantile(x,.25):.3g}–{np.quantile(x,.75):.3g}] (n={x.size})" if x.size else "–"
        P(f"| {m} | {q(a)} | {q(b)} |")
open('docs/results/vw_af_demand_compare.md', 'w').write("\n".join(L)); print("\n".join(L))
