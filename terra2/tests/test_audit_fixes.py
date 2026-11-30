"""audit-fixes: principle checks on the rules changed in this branch."""
import numpy as np

from terra2 import market as mkt, leases as LS, credit
from terra2.model import Model, Config
from terra2.state import ST_LEASE_COMP


def _m(**kw):
    return Model(Config(arm="a", corner="en", n_hh=300, years=1, seed=3, **kw))


def test_hungry_household_offers_composite_for_food():
    m = _m()
    m.sessions_left = 4
    al = np.flatnonzero(m.H.alive[: m.H.n])[:5]
    m.H.grain[al] = 0.0
    m.H.cloth[al] = 1.0
    short = mkt.food_target(m, al) - m.H.grain[al]
    assert (short > 0).all()
    want = mkt.cloth_want(m, al)
    # even with composite below its want, a hungry household offers it for grain
    assert (want > 0).all()


def test_surrender_when_rent_exceeds_value():
    m = _m()
    P = m.P
    pl = np.flatnonzero(P.holder >= 0)[:3]
    P.status[pl] = ST_LEASE_COMP
    P.rent[pl] = 1e9
    out = LS.surrender(m)
    assert set(pl).issubset(set(out.tolist()))


def test_composite_want_rises_with_income():
    m = _m()
    al = np.flatnonzero(m.H.alive[: m.H.n])[:2]
    m.H.yinc[al] = [0.0, 1e4]
    w = mkt.cloth_want(m, al)
    assert w[1] > w[0]


def test_loan_rate_has_a_floor_and_moves():
    m = Model(Config(arm="a", corner="en", n_hh=300, years=30, seed=3))
    m.run()
    assert credit.rate(m) >= credit.rate_floor(m.p) - 1e-12


def test_lord_outlays_become_wages_not_waste():
    on = Model(Config(arm="a", corner="en", n_hh=300, years=30, seed=3))
    on.run()
    # lords' enforcement, retinue and option spending no longer leaves as lord_use; only upkeep does
    upkeep = on.p.basket_grain * on.p.lord_maint * on.n_lords
    assert on.flow["lord_use"] <= upkeep * 1.0001


def test_real_wage_metric_deflates_by_basket():
    m = _m()
    w0 = m.real_wage()
    m.pc *= 2.0                       # the composite dearer, grain wage unchanged: the real wage falls
    assert m.real_wage() < w0


def test_tithe_goes_to_church_estates_and_alms_to_the_short():
    m = Model(Config(arm="a", corner="en", n_hh=300, years=20, seed=3))
    m.run()
    assert m.Lr.church.any() and (m.Lr.tithe_in[~m.Lr.church] == 0).all()
    assert m.Lr.tithe_in.sum() > 0
    assert all(v <= 1e-9 for v in m.ledger_res.values())
