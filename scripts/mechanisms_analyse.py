"""Summary of the D-7..D-13 sweep: viability, plague trough, real wage path, and the new mechanisms."""
import pathlib, pickle, sys
import numpy as np
RES = pathlib.Path(__file__).resolve().parents[1] / "results"
NAME = sys.argv[1] if len(sys.argv) > 1 else "vw_mechanisms"
D = pickle.load((RES / f"{NAME}.pkl").open("rb"))
rs = [r for r in D["prior"] if r.get("ok")]


def med(x, a, b):
    x = np.asarray(x, float)[a:b]
    x = x[np.isfinite(x)]
    return float(np.median(x)) if x.size else np.nan


def window_stats(runs, label):
    out = {k: [] for k in ("trough", "rec300", "w1_10", "w11_30", "w31_100", "peak_year", "town_pre", "town_post",
                           "serv_pre", "serv_post", "servf_post", "ale_pre", "ale_post", "tithe", "tax",
                           "marr_pre", "marr_post", "spoil", "export", "import", "arable_pre",
                           "arable_post", "dairy_post", "celib_pre", "ys_late", "dues_share", "landless_pre")}
    for r in runs:
        pl = np.asarray(r["plague"])
        fp = np.flatnonzero(pl > 0)
        if not fp.size or fp[0] < 30 or fp[0] + 100 > len(r["pop"]):
            continue
        t = fp[0]
        pop = np.asarray(r["pop"], float)
        P = pop[t - 20:t].mean()
        out["trough"].append(pop[t:t + 200].min() / P)
        out["rec300"].append(pop[min(t + 300, pop.size - 1)] / P)
        w = np.asarray(r["wage_basket"], float)
        w0 = np.nanmean(w[t - 30:t])
        out["w1_10"].append(np.nanmean(w[t + 1:t + 11]) / w0)
        out["w11_30"].append(np.nanmean(w[t + 11:t + 31]) / w0)
        out["w31_100"].append(np.nanmean(w[t + 31:t + 101]) / w0)
        out["peak_year"].append(int(np.nanargmax(w[t + 1:t + 151])) + 1)
        tp = np.asarray(r["pop_town"], float) / np.maximum(pop, 1)
        out["town_pre"].append(np.nanmean(tp[t - 30:t]))
        out["town_post"].append(np.nanmean(tp[t + 1:t + 101]))
        sv = np.asarray(r["servant_share"], float)
        out["serv_pre"].append(np.nanmean(sv[t - 30:t]))
        out["serv_post"].append(np.nanmean(sv[t + 1:t + 101]))
        out["servf_post"].append(np.nanmean(np.asarray(r["servant_f_share"], float)[t + 1:t + 101]))
        a = np.asarray(r["ale_pc"], float)
        out["ale_pre"].append(np.nanmean(a[t - 30:t]))
        out["ale_post"].append(np.nanmean(a[t + 1:t + 101]))
        out["tithe"].append(np.nanmean(r["tithe_share"]))
        out["tax"].append(np.nanmean(r["tax_share"]))
        for k_out, k_in, a, b in (("spoil", "spoil_share", 0, None), ("export", "export_share", 0, None),
                                  ("import", "import_share", 0, None), ("arable_pre", "arable_share", t - 30, t),
                                  ("arable_post", "arable_share", t + 1, t + 101), ("dairy_post", "dairy_share", t + 1, t + 101),
                                  ("celib_pre", "celib_share", t - 30, t), ("ys_late", "yield_seed", 300, None),
                                  ("dues_share", "dues_share", 0, None), ("landless_pre", "landless_share", t - 30, t)):
            if k_in in r:
                out[k_out].append(np.nanmean(np.asarray(r[k_in], float)[a:b]))
        ma = np.asarray(r["marr_age"], float)
        out["marr_pre"].append(np.nanmean(ma[t - 30:t]))
        out["marr_post"].append(np.nanmean(ma[t + 1:t + 61]))
    print(f"\n{label} (n = {len(out['trough'])}):")
    for k, v in out.items():
        v = np.asarray(v, float)
        if v.size:
            print(f"  {k:10s} median {np.nanmedian(v):.3g}  IQR {np.nanpercentile(v, 25):.3g}–{np.nanpercentile(v, 75):.3g}")


s = np.array([med(r["burn_yield_seed"], -10, None) for r in rs])
bmin = np.array([np.min(r["burn_pop"]) / r["pop_start"] for r in rs])
rmin = np.array([np.min(r["pop"]) / r["pop0"] for r in rs])
v = np.array([r["viable"] for r in rs])
print(f"Runs {len(rs)} (failed {len(D['prior']) - len(rs)}); viable {v.mean():.2f}")
for a, b in [(0, 2), (2, 2.5), (2.5, 2.9), (2.9, 3.4), (3.4, 4), (4, 4.5), (4.5, 99)]:
    mm = (s >= a) & (s < b)
    print(f"  ratio {a}–{b}: n {mm.sum()}, viable {v[mm].mean() if mm.any() else float('nan'):.2f}")
inw = (s >= 2.9) & (s <= 4.5)
print(f"In window: burn-in fail {(bmin[inw] < 0.2).mean():.2f}, run fail {((bmin[inw] >= 0.2) & (rmin[inw] < 0.2)).mean():.2f}")
window_stats([r for r, k in zip(rs, inw & (bmin >= 0.2)) if k], "In-window worlds that survive the burn-in")
window_stats([r for r in D["centre"] if r.get("ok")], "Centre values")
