"""Experiments for Stage 1a (spec v1.2 §4): prior draws, arms, nulls, mediator, 2×2, Sobol, sweeps, patterns.

Paired comparisons use common random numbers: draw i has the same parameter values and the same seed in every
arm and null. Rates are reported unconditionally and conditional on viability.
"""
from __future__ import annotations

import multiprocessing as mp
from dataclasses import asdict

import numpy as np

from .register import CONST, build_stage1a, FR, EV
from .model import Model, Config
from . import observe as O

EPS = CONST["eps"]
KEEP = ("pop", "mkt_land", "wage_share", "rent_wage", "kappa_mean", "holdings_lt_hstar", "holdings_ge_18",
        "colonised", "subdivided", "harvest", "pg_post", "stocks_pre", "mkt_land_nd", "wage_share_nd", "plague",
        "hh_size", "wage_real", "rent_acre", "landless_share", "wage_income_landless", "N_mean", "output_pc",
        "pg_nom", "wage_nom", "P_level", "flights", "bindings", "conversions", "exits", "withholds", "comp_share",
        "yield_seed", "marr_age", "niche_avail", "celib_share", "wage_basket", "tithe_share", "tax_share", "ale_pc", "servant_share", "servant_f_share", "pop_town",
        "mig_to_town", "mig_from_town", "town_income_gap",
        "spoil_share", "export_share", "import_share", "arable_share", "dairy_share", "dues_share")


# ------------------------------------------------------------------ prior draws
def sample_draw(R, rng, width=1.0, variant="core", only=None):
    """One parameter draw: fr and ev uniform over their prior ranges (scaled by ``width`` about the centre);
    struct at their values. ``only`` restricts the draw to a set of names (others at centre)."""
    out = {}
    for p in R.select(variant):
        if p.cls not in (FR, EV) or p.lo is None:
            continue
        if only is not None and p.name not in only:
            continue
        lo = p.value - width * (p.value - p.lo)
        hi = p.value + width * (p.hi - p.value)
        if p.lo >= 0:
            lo = max(lo, 0.0)
        out[p.name] = float(rng.uniform(lo, hi))
    _consistency(out, R)
    return out


def _consistency(d, R):
    """Keep drawn shares coherent (holding classes sum ≤ 1; quality shares ≤ 1; κ weights ≥ 0)."""
    for a, b in (("villein_large", "villein_mid"), ("free_large", "free_mid"), ("quality_share_q1", "quality_share_q3")):
        va = d.get(a, R[a])
        vb = d.get(b, R[b])
        if va + vb > 1.0:
            s = va + vb
            d[a], d[b] = va / s, vb / s
    for k in ("a1", "a2", "a3"):
        if k in d:
            d[k] = max(d[k], 0.0)


# ------------------------------------------------------------------ running
def _summary(m):
    s = m.series()
    p = m.p
    out = {k: s[k].astype(np.float32) for k in KEEP if k in s}
    out["class"] = O.classify(s, p)
    out["class_nd"] = O.classify(s, p, "mkt_land_nd", "wage_share_nd") if np.isfinite(s["mkt_land_nd"]).any() else None
    out["viable"] = O.viable_two_part(s, m.pop_start, m.pop0, p, m.ledger_res, m.burn["pop"])
    out["viable_start"] = O.viable(s, m.pop_start, p, m.ledger_res, m.burn["pop"])   # from-burn-in-start rule
    out["viable_t0"] = O.viable(s, m.pop0, p, m.ledger_res)        # look-1 definition, for comparison
    out["pop0"] = m.pop0
    out["pop_start"] = m.pop_start
    out["burn_pop"] = m.burn["pop"].astype(np.float32)
    out["burn_yield_seed"] = m.burn["yield_seed"].astype(np.float32)
    out["ledger_max"] = float(max(m.ledger_res.values()))
    out["events"] = list(m.events)
    out["bid_stats"] = np.asarray(getattr(m, "bid_stats", [])[: CONST["per_100"] * CONST["per_100"]], dtype=np.float32)
    return out


def run_one(job):
    cfg = Config(**job)
    try:
        m = Model(cfg)
        m.run()
        r = _summary(m)
        r["ok"] = True
    except Exception as e:  # a failed run is recorded, never silently dropped
        r = {"ok": False, "error": repr(e), "class": {"takeoff": False}, "viable": False}
    r["job"] = {k: v for k, v in job.items() if k != "overrides"}
    return r


def run_jobs(jobs, procs=2):
    if procs <= 1:
        return [run_one(j) for j in jobs]
    with mp.get_context("fork").Pool(procs) as pool:
        return pool.map(run_one, jobs, chunksize=1)


def jobs_for(draws, arm, corner, years, n_hh, **extra):
    return [dict(arm=arm, corner=corner, years=years, n_hh=n_hh, seed=i, overrides=dict(d), **extra)
            for i, d in enumerate(draws)]


# ------------------------------------------------------------------ statistics
def rate(results, key="takeoff", viable_only=False):
    xs = [r["class"][key] for r in results if r.get("ok") and (r["viable"] or not viable_only)]
    return float(np.mean(xs)) if xs else np.nan, len(xs)


def paired_diff_ci(a, b, rng, n_boot, key="takeoff"):
    x = np.array([float(r["class"][key]) for r in a])
    y = np.array([float(r["class"][key]) for r in b])
    d = x - y
    boots = [d[rng.integers(0, d.size, d.size)].mean() for _ in range(n_boot)]
    lo, hi = np.percentile(boots, [CONST["ci_lo"], CONST["ci_hi"]])
    return float(d.mean()), float(lo), float(hi)


def binom_upper(k, n):
    """Upper 95% (Wilson) bound of a binomial rate."""
    if n == 0:
        return np.nan
    z = CONST["z95"]
    ph = k / n
    den = 1 + z * z / n
    c = ph + z * z / (2 * n)
    w = z * np.sqrt(ph * (1 - ph) / n + z * z / (2 * n) ** 2)
    return float((c + w) / den)


def mde(n, p0=CONST["mde_base_rate"]):
    """Minimum detectable paired difference in rates at 80% power, two-sided 5% (normal approximation)."""
    return float((CONST["z95"] + CONST["z80"]) * np.sqrt(2 * p0 * (1 - p0) / max(n, 1)))
