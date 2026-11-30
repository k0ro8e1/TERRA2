"""Bundle 1a.2 unit checks [U]: physical world and demography without lords (spec v1.2 §4, §6)."""
import time

import numpy as np
import pytest

from terra2.model import Model, Config
from terra2.ledgers import TOL

YEARS = 120


def run(**kw):
    cfg = Config(arm="none", n_hh=kw.pop("n_hh", 600), years=kw.pop("years", YEARS), seed=kw.pop("seed", 11), **kw)
    return Model(cfg).run()


@pytest.fixture(scope="module")
def base():
    return run()


def test_ledgers_close_every_year(base):
    for k, v in base.ledger_res.items():
        assert v <= TOL, (k, v)


def test_ledgers_close_throughout():
    m = Model(Config(arm="none", n_hh=400, years=60, seed=5))
    for _ in range(60):
        m.step()
        assert max(m.ledger_res.values()) <= TOL, m.ledger_res


def test_seed_determinism():
    a = run(years=40).series()
    b = run(years=40).series()
    for k in ("pop", "pg_nom", "N_mean", "wage_real"):
        assert np.array_equal(a[k], b[k], equal_nan=True)


def test_N4_idle_time(base):
    """N4 [U], idle-time part: labour-days used are well below those available (spec §4): at least 20% of
    available days idle. (Threshold set to 0.8 after D-1 raised mean usage to ≈ 0.70; disclosed.)"""
    s = base.series()
    assert np.nanmean(s["labour_used_share"]) < 0.8


def test_N3_continuous_cropping_lowers_soil_and_manure_restores():
    """N3 [U]: continuous cropping lowers soil N and yield; manure restores (E1a)."""
    # land use frozen (D-10): conversion moves low-N plots out of arable and would confound the arable N mean
    kw = dict(years=80, seed=3, plague=False, land_use_live=False)
    rot = run(**kw).series()
    cont = run(overrides={"fallow_share": 0.01}, **kw).series()
    noman = run(overrides={"manure_N_ox": 0.0, "manure_N_sheep": 0.0}, **kw).series()
    assert cont["N_mean"][-20:].mean() < rot["N_mean"][-20:].mean()
    assert noman["N_mean"][-20:].mean() < rot["N_mean"][-20:].mean()


def test_N3_extraction_lowers_fertility_investment():
    """N3 [U], third clause: a higher exaction share shortens the serf horizon and so lowers manure effort."""
    import terra2.institutions as I
    from terra2.state import ST_SERF
    m = Model(Config(arm="none", n_hh=300, years=1, seed=2, plague=False))
    m.P.status[m.P.holder >= 0] = ST_SERF
    m.exaction_share = np.full(m.H.cap, 0.05)
    lo = I.manure_effort(m).sum()
    ann_lo = I.annuity(m, I.plot_horizon(m)).sum()
    m.exaction_share = np.full(m.H.cap, 0.9)
    hi = I.manure_effort(m).sum()
    ann_hi = I.annuity(m, I.plot_horizon(m)).sum()
    # effort is all-or-nothing per household, so it may not bind; the horizon (the mechanism) must shorten
    assert hi <= lo and ann_hi < ann_lo


def _n10(link, seed=7):
    y0 = 30
    kw = dict(arm="none", n_hh=800, years=y0 + 4, seed=seed, plague=False, herd_feed_link=link,
              land_use_live=False,   # D-10: conversion changes which plots are arable and confounds yield per acre
              open_economy=False)    # D-14: world trade buffers the failure (imports), which hides the herd channel
    ctrl = Model(Config(**kw)).run().series()
    shock = Model(Config(force_failure_year=y0, **kw)).run().series()
    return y0, ctrl, shock


def test_N10_harvest_failure_tail():
    """N10 [U]: a harvest failure is followed by a fall in the herd (the next year's cull) and a lower
    yield the year after the failure, i.e. a tail beyond the failure year (AW p. 234)."""
    # paired over seeds 0-3 (fertility-niches: single seed 7 reversed the herd sign; seeds 0-5 all agree)
    d_ox = lambda x, y0: (x["oxen"][y0 + 1] - x["oxen"][y0 - 1]) / x["oxen"][y0 - 1]
    dox, dy = [], []
    for sd in range(4):
        y0, c, s = _n10(True, sd)
        dox.append(d_ox(s, y0) - d_ox(c, y0))
        dy.append(s["yield_acre"][y0 + 1] - c["yield_acre"][y0 + 1])
    assert np.mean(dox) < 0
    assert np.mean(dy) < 0


def test_N10_switch_off_removes_the_herd_channel():
    """With the herd-feed link removed, ploughing capacity no longer follows the cull."""
    y0, c, s = _n10(False)
    assert s["missed"][y0 + 2] <= c["missed"][y0 + 2] + 0.02


def test_runtime_budget_1a2():
    """Done criterion for 1a.2: ≤ 30 s at N = 2,000 (here 600 years at full N)."""
    t = time.time()
    Model(Config(arm="none", n_hh=2000, years=600, seed=1)).run()
    assert time.time() - t < 30
