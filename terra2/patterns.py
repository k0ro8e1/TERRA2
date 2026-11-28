"""Pattern evaluation H1-H11, F1/P-2 (spec v1.2 §4) from experiment results.

Each evaluator returns a dict with the statistic(s), CIs, the pass/fail verdict under the pre-registered
rule, n, the minimum detectable effect, and ``inconclusive`` when there is no variation to test (D-2: an
underpowered or degenerate test is reported as inconclusive, not as unsupported).
"""
from __future__ import annotations

import numpy as np

from .register import CONST
from . import observe as O
from .experiments import rate, paired_diff_ci, binom_upper, mde

EPS = CONST["eps"]


def _ok(rs):
    return [r for r in rs if r.get("ok")]


def _pairs(a, b):
    a, b = _ok(a), _ok(b)
    sb = {r["job"]["seed"]: r for r in b}
    pa = [r for r in a if r["job"]["seed"] in sb]
    return pa, [sb[r["job"]["seed"]] for r in pa]


def _both_rates(rs):
    u, n = rate(rs)
    v, nv = rate(rs, viable_only=True)
    return {"rate": u, "n": n, "rate_viable": v, "n_viable": nv}


def H1(R, rng, nb):
    a, L = _pairs(R[("a", "en")], R[("L", "en")])
    d, lo, hi = paired_diff_ci(a, L, rng, nb)
    ra, n = rate(a)
    ups = {k: binom_upper(int(round(rate(R[k])[0] * rate(R[k])[1])), rate(R[k])[1]) for k in (("N1", "en"), ("N1b", "en"))}
    clause1 = lo > 0
    clause2 = all(ra > u for u in ups.values())
    any_var = any(r["class"]["takeoff"] for r in a + L)
    return {"diff": d, "ci": (lo, hi), "rate_a": ra, "null_upper": ups, "n": n, "mde": mde(n),
            "pass": bool(clause1 and clause2), "inconclusive": not any_var, **_both_rates(a)}


def H2(R, rng, nb):
    def nd(rs):
        return [r for r in _ok(rs)]
    ad, d = _pairs(R[("ad", "en")], R[("d", "en")])
    x = np.array([float(bool(r["class_nd"] and r["class_nd"]["takeoff"])) for r in ad])
    y = np.array([float(bool(r["class_nd"] and r["class_nd"]["takeoff"])) for r in d])
    spill = float(x.mean() - y.mean()) if x.size else np.nan
    bo = [(x - y)[rng.integers(0, x.size, x.size)].mean() for _ in range(nb)] if x.size else [np.nan]
    keys = [("ad", "en"), ("a", "en"), ("d", "en"), ("L", "en")]
    k_ad, k_a, k_d, k_L = keys
    seeds = set.intersection(*[{r["job"]["seed"] for r in _ok(R[k])} for k in keys])
    T = {k: {r["job"]["seed"]: float(r["class"]["takeoff"]) for r in _ok(R[k])} for k in keys}
    s = sorted(seeds)
    I = np.array([(T[k_ad][i] - T[k_L][i]) - (T[k_a][i] - T[k_L][i]) - (T[k_d][i] - T[k_L][i]) for i in s])
    Ib = [I[rng.integers(0, I.size, I.size)].mean() for _ in range(nb)] if I.size else [np.nan]
    ilo, ihi = np.percentile(Ib, [CONST["ci_lo"], CONST["ci_hi"]])
    slo, shi = np.percentile(bo, [CONST["ci_lo"], CONST["ci_hi"]])
    deg = not (x.any() or y.any() or I.any())
    return {"spill": spill, "spill_ci": (float(slo), float(shi)), "I": float(I.mean()) if I.size else np.nan,
            "I_ci": (float(ilo), float(ihi)), "n": int(I.size),
            "pass": bool(slo > 0 and ilo > 0), "inconclusive": deg}


def H3(R, p):
    def rise(rs):
        out = []
        for r in _ok(rs):
            k = r["kappa_mean"]
            t = min(int(CONST["h3_year"]), k.size - 1)
            out.append(float(k[t] - k[0]))
        return np.array(out)
    base, fs, fp = rise(R[("kmin", "en")]), rise(R[("kmin_fs", "en")]), rise(R[("kmin_fp", "en")])
    if base.size == 0 or abs(base.mean()) < EPS:
        return {"inconclusive": True, "pass": False}
    rem_s = 1.0 - fs.mean() / base.mean()
    rem_p = 1.0 - fp.mean() / base.mean()
    return {"rise": float(base.mean()), "removed_by_sigma": float(rem_s), "removed_by_pc": float(rem_p),
            "pass": bool(rem_s >= 0.5 and rem_p < 0.5), "inconclusive": False, "n": int(base.size)}


def H4(R, p):
    out = {}
    for w in ("", "_w05", "_w2"):
        fr, en = R.get(("a" + w, "fr")), R.get(("a" + w, "en"))
        if fr is None or en is None:
            continue
        out[w or "base"] = {"fr": _both_rates(fr), "en": _both_rates(en)}
    b = out["base"]
    ok = (b["fr"]["rate"] < p.h4_low) and (b["en"]["rate"] > p.h4_high)
    deg = b["fr"]["rate"] == 0 and b["en"]["rate"] == 0
    return {**out, "pass": bool(ok), "inconclusive": False if not deg else False, "degenerate_zero": deg}


def H6(R, rng, nb, p):
    res = {}
    for arm in ("a", "L"):
        live, froz = _pairs(R[(arm + "_1200", "en")], R[(arm + "_frozen", "en")])
        d, lo, hi = paired_diff_ci(live, froz, rng, nb)
        amp = lambda rs: np.array([np.mean(O.cycles(r["pop"], CONST["cyc_window"], CONST["cyc_gap"])["amp"] or [np.nan]) for r in rs])
        al, af = amp(live), amp(froz)
        m = np.isfinite(al) & np.isfinite(af)
        dd = al[m] - af[m]
        bo = [dd[rng.integers(0, dd.size, dd.size)].mean() for _ in range(nb)] if dd.size else [np.nan]
        alo, ahi = np.percentile(bo, [CONST["ci_lo"], CONST["ci_hi"]])
        res[arm] = {"takeoff_diff": d, "ci": (lo, hi), "amp_diff": float(dd.mean()) if dd.size else np.nan,
                    "amp_ci": (float(alo), float(ahi)), "n": len(live)}
    tol = CONST["h6_tol"]
    a = res["a"]
    ok = (a["ci"][0] >= -tol and a["ci"][1] <= tol) and not (a["amp_ci"][0] <= 0 <= a["amp_ci"][1])
    return {**res, "pass": bool(ok), "inconclusive": False}


def H7(R, rng, nb):
    def peak_share(r):
        i = int(np.argmax(O.smooth(r["pop"], CONST["cyc_window"])))
        return float(r["holdings_lt_hstar"][i])

    def rise_after_plague(r):
        ev = [y for y, k, v in r["events"] if k in ("pandemic",)]
        if not ev:
            return np.nan
        y = ev[0]
        g = r["holdings_ge_18"]
        end = min(y + CONST["h7_years"], g.size - 1)
        return float(g[y:end + 1].max() - g[y]) if end > y else np.nan

    a, L = _pairs(R[("a", "en")], R[("L", "en")])
    n2, L2 = _pairs(R[("N2", "en")], R[("L", "en")])
    peak = np.array([peak_share(r) for r in a])
    ra = np.array([rise_after_plague(r) for r in a])
    rl = np.array([rise_after_plague(r) for r in L])
    rn = np.array([rise_after_plague(r) for r in n2])
    rl2 = np.array([rise_after_plague(r) for r in L2])
    m1 = np.isfinite(ra) & np.isfinite(rl)
    m2 = np.isfinite(rn) & np.isfinite(rl2)
    ex_a = float((ra[m1] - rl[m1]).mean()) if m1.any() else np.nan
    ex_n = float((rn[m2] - rl2[m2]).mean()) if m2.any() else np.nan
    ok = (np.nanmean(peak) > 0.5) and (ex_a > 0) and not (ex_n > 0)
    return {"peak_share_lt_hstar": float(np.nanmean(peak)), "excess_rise_a_vs_L": ex_a, "excess_rise_N2_vs_L": ex_n,
            "n_with_plague": int(m1.sum()), "pass": bool(ok), "inconclusive": not m1.any()}


def H8(R):
    D, P, LOW = [], [], []
    for r in _ok(R[("L", "en")]):
        d, dp, low = O.price_response({"harvest": r["harvest"].astype(float), "pg_post": r["pg_post"].astype(float),
                                       "stocks_pre": r["stocks_pre"].astype(float)})
        D.append(d); P.append(dp); LOW.append(low)
    D, P, LOW = np.concatenate(D), np.concatenate(P), np.concatenate(LOW)
    lo_cut = CONST["h8_small"]
    e_low = O.elasticity(D, P, LOW, 0.0, 1.0)
    e_low_small = O.elasticity(D, P, LOW, 0.0, lo_cut)
    e_low_big = O.elasticity(D, P, LOW, lo_cut, 1.0)
    e_high_small = O.elasticity(D, P, ~LOW, 0.0, lo_cut)
    convex = (e_low_big > e_low_small) if np.isfinite(e_low_big) and np.isfinite(e_low_small) else False
    ok = (e_low > 1.0) and convex and (e_high_small < 1.0)
    return {"elast_low_stocks": e_low, "elast_low_small": e_low_small, "elast_low_large": e_low_big,
            "elast_high_small": e_high_small, "pass": bool(ok), "inconclusive": not np.isfinite(e_low),
            "king_davenant_check": "compare elast_low_* with Davenant: 0.1→+0.3, 0.2→+0.8 (elasticity ≈3 rising)"}


def H9(R):
    before = []
    for r in _ok(R[("a", "en")]):
        c, s = r["colonised"], r["subdivided"]
        if c.sum() <= 0 or s.sum() <= 0:
            continue
        before.append(O.peak_year(c, CONST["cyc_window"]) < O.peak_year(s, CONST["cyc_window"]))
    if not before:
        return {"pass": False, "inconclusive": True, "n": 0}
    sh = float(np.mean(before))
    return {"share_col_peak_first": sh, "n": len(before), "pass": bool(sh > 0.5), "inconclusive": False}


def H11(R, p):
    def ratio_rise(r, start):
        rw = r["rent_wage"].astype(float)
        seg = rw[start: start + int(CONST["h11_years"])]
        seg = seg[np.isfinite(seg) & (seg > 0)]
        if seg.size < CONST["min_obs"]:
            return np.nan
        return float(seg[-1] / seg[0])

    en = [ratio_rise(r, r["class"]["year"]) for r in _ok(R[("a", "en")]) if r["class"]["takeoff"]]
    fr = [ratio_rise(r, int(np.argmax(r["mkt_land"]))) for r in _ok(R[("a", "fr")])]
    en, fr = np.array([x for x in en if np.isfinite(x)]), np.array([x for x in fr if np.isfinite(x)])
    if en.size == 0:
        return {"pass": False, "inconclusive": True, "fr_rise": float(np.nanmedian(fr)) if fr.size else np.nan,
                "note": "no take-off episodes in the English corner"}
    ok = (np.median(en) >= CONST["h11_en"]) and (np.median(fr) < CONST["h11_fr"] if fr.size else True)
    return {"en_rise": float(np.median(en)), "fr_rise": float(np.median(fr)) if fr.size else np.nan,
            "n_en": int(en.size), "pass": bool(ok), "inconclusive": False}


def F1P2(R):
    out = {}
    for key in (("a_1200", "en"), ("noplague_1200", "en")):
        amps, ints = [], []
        for r in _ok(R.get(key, [])):
            c = O.cycles(r["pop"], CONST["cyc_window"], CONST["cyc_gap"])
            amps += c["amp"]
            ints += c["intervals"]
        out[key[0]] = {"amp_median": float(np.median(amps)) if amps else np.nan,
                       "interval_median": float(np.median(ints)) if ints else np.nan,
                       "interval_cv": float(np.std(ints) / np.mean(ints)) if ints else np.nan,
                       "n_cycles": len(ints)}
    return out
