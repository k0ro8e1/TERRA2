"""D-21 ported to audit-fixes: dues follow the lord's demand."""
import numpy as np

from terra2.model import Model, Config


def _run(years=40, **kw):
    m = Model(Config(arm="a", corner="en", n_hh=300, years=years, seed=5, **kw))
    m.run()
    return m


def test_dues_do_not_exceed_lords_need():
    m = _run(years=40)
    dues, need = m.Lr.dues_after, m.Lr.dues_need
    assert (dues <= need * (1.0 + m.p.dues_step) * (1.0 + 1e-6) + 1e-6).all() or dues.sum() == 0
    assert all(v <= 1e-9 for v in m.ledger_res.values())


def test_candidate_ages_consistent_and_bounded():
    """D-22: candidates carry real ages; row totals match, nobody marries below marr_min_age or after the end of
    fecundity, and the emergent peasant marriage age is a real age inside the candidate span."""
    from terra2 import candidates as CA
    m = _run(years=60)
    assert CA.check(m.H) == 0.0
    a = m.series()["marr_age"]
    a = a[np.isfinite(a)]
    assert a.size and (a >= m.p.marr_min_age).all() and (a <= m.p.fecund_end_age).all()
    assert all(v <= 1e-9 for v in m.ledger_res.values())


def test_seniority_raises_marriage_age():
    a = _run(years=80, seniority=True).series()["marr_age"]
    b = _run(years=80, seniority=False).series()["marr_age"]
    assert np.nanmean(a) > np.nanmean(b)


def test_celibates_aged_and_cohort_measure():
    """D-23: celibates carry ages (row totals match), and the never-married share is a share."""
    from terra2 import candidates as CA
    m = _run(years=60)
    assert CA.check(m.H) == 0.0
    nm = np.asarray(m.series()["never_married"], float)
    nm = nm[np.isfinite(nm)]
    assert nm.size and ((nm >= 0) & (nm <= 1)).all()
    assert all(v <= 1e-9 for v in m.ledger_res.values())


def test_realised_fallow_share_used():
    """D-24: the rotation fallows 1/k of the arable, and every reader uses that realised share."""
    m = Model(Config(arm="a", corner="en", n_hh=300, years=1, seed=5, overrides={"fallow_share": 0.40}))
    assert m.p.fallow_k == 2 and m.p.fallow_real == 0.5
    shares = []
    for y in range(m.p.fallow_k):          # over a full cycle every arable plot rests once
        m.year = y
        rot = m._rotation()
        shares.append(float((rot[rot >= 0] == 0).mean()))
    assert abs(np.mean(shares) - m.p.fallow_real) < 1e-9


def test_children_have_ages_and_leave_at_entry_age():
    """D-25 (1): children carry ages, row totals match, and none is older than cand_entry_age - 1."""
    from terra2 import candidates as CA
    m = _run(years=40)
    assert CA.check(m.H) == 0.0
    assert m.H.chage.shape[1] == int(m.p.cand_entry_age)


def test_age_specific_fertility_matches_levine_at_his_age():
    """D-25 (2): completed marital fertility for a marriage at marr_age_peasant equals tfr_marital_peasant, and
    rates fall with age."""
    m = Model(Config(arm="a", corner="en", n_hh=200, years=1, seed=0))
    p = m.p
    tot = sum(float(m._fert_by_age(a)) for a in range(int(p.marr_age_peasant), int(p.fecund_end_age)))
    assert abs(tot - p.tfr_marital_peasant) < 1e-9
    assert m._fert_by_age(22) > m._fert_by_age(37) > 0 and m._fert_by_age(p.fecund_end_age) == 0
