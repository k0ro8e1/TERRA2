"""Outcome classifier and pattern statistics (spec v1.2 §4). Pure functions of a run's annual series."""
from __future__ import annotations

import numpy as np

from .register import CONST

EPS = CONST["eps"]


def runs_of(mask):
    """(start, length) of every run of True values."""
    m = np.concatenate([[False], np.asarray(mask, bool), [False]])
    d = np.diff(m.astype(int))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return list(zip(starts, ends - starts))


def classify(s, p, land_key="mkt_land", wage_key="wage_share"):
    """Take-off: market-allocated land ≥ takeoff_land and wage share ≥ takeoff_wage, both in each of
    takeoff_years consecutive years. Halted: after take-off, either below for halt_years consecutive years.
    Restrained: took off and the market-land share's linear trend over restrain_years after take-off is not
    significantly above zero."""
    land, wage = np.nan_to_num(s[land_key]), np.nan_to_num(s[wage_key])
    both = (land >= p.takeoff_land) & (wage >= p.takeoff_wage)
    X = int(p.takeoff_years)
    out = {"takeoff": False, "year": -1, "halted": False, "restrained": False}
    for st, ln in runs_of(both):
        if ln >= X:
            out["takeoff"], out["year"] = True, int(st)
            break
    if not out["takeoff"]:
        return out
    after = ~both[out["year"] + X:]
    out["halted"] = any(ln >= int(p.halt_years) for _, ln in runs_of(after))
    w = int(p.restrain_years)
    seg = land[out["year"]: out["year"] + w]
    if seg.size >= w // 2:
        t = np.arange(seg.size)
        b, a = np.polyfit(t, seg, 1)
        resid = seg - (a + b * t)
        se = np.sqrt(resid.var() / max(((t - t.mean()) ** 2).sum(), EPS))
        out["restrained"] = not (b - CONST["z90"] * se > 0)
    return out


def viable_two_part(s, pop_start, pop0, p, ledger_res, burn_pop):
    """Adopted 2026-11-30: (i) the burn-in never falls below viability_floor × the population at its start, and
    (ii) the run never falls below viability_floor × the settled population at t0. Ledgers must close."""
    b = np.asarray(burn_pop, float)
    ok_b = b.size == 0 or b.min() >= p.viability_floor * pop_start
    return bool(ok_b and viable(s, pop0, p, ledger_res))


def viable(s, pop0, p, ledger_res, burn_pop=None):
    """Population never below viability_floor × pop0, ledgers closed. With burn_pop given (viability-window),
    pop0 is the population at the start of the burn-in and the burn-in years count too."""
    pop = s["pop"]
    if burn_pop is not None and np.size(burn_pop):
        pop = np.concatenate([np.asarray(burn_pop, float), np.asarray(pop, float)])
    ok = pop.size > 0 and pop.min() >= p.viability_floor * pop0
    ok = ok and all(v <= CONST["ledger_tol"] for v in ledger_res.values())
    return bool(ok)


def smooth(x, w):
    x = np.asarray(x, float)
    w = max(1, min(int(w), x.size))
    k = np.ones(w) / w
    return np.convolve(np.asarray(x, float), k, mode="same")


def cycles(pop, window, min_gap):
    """Peaks and troughs of the smoothed population: local maxima at least min_gap apart."""
    sm = smooth(pop, window)
    pk = [i for i in range(1, sm.size - 1) if sm[i] >= sm[i - 1] and sm[i] > sm[i + 1]]
    kept = []
    for i in pk:
        if not kept or i - kept[-1] >= min_gap:
            kept.append(i)
        elif sm[i] > sm[kept[-1]]:
            kept[-1] = i
    amps, intervals = [], []
    for a, b in zip(kept[:-1], kept[1:]):
        tr = sm[a:b + 1].min()
        amps.append(tr / max(sm[a], EPS))
        intervals.append(b - a)
    return {"peaks": kept, "amp": amps, "intervals": intervals, "smooth": sm}


def price_response(s):
    """H8: realised transaction-price response to the harvest deficit, by carried-over stock level."""
    h, pg, st = s["harvest"], s["pg_post"], s["stocks_pre"]
    trend = smooth(h, CONST["h8_window"])
    deficit = 1.0 - h / np.maximum(trend, EPS)
    dlogp = np.diff(np.log(np.maximum(pg, EPS)), prepend=np.log(max(pg[0], EPS)))
    low = st < np.median(st)
    return deficit, dlogp, low


def elasticity(deficit, dlogp, mask, lo, hi):
    sel = mask & (deficit > lo) & (deficit <= hi)
    if sel.sum() < CONST["min_obs"]:
        return np.nan
    return float(np.polyfit(deficit[sel], dlogp[sel], 1)[0])


def peak_year(x, window):
    sm = smooth(np.nan_to_num(x), window)
    return int(np.argmax(sm)) if sm.size else -1
