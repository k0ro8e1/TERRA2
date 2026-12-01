"""Bundles 1a.3 and 1a.4 unit checks [U]: lords, tenure, resistance, leases, arms (spec v1.2 §4, §6)."""
import numpy as np
import pytest

from terra2.model import Model, Config
from terra2.ledgers import TOL
from terra2 import observe as O
from terra2 import institutions as I
from terra2.state import ST_LEASE_COMP, ST_SERF, ST_CUSTOMARY, ST_FREE, USE_WASTE

N, Y = 600, 150


def run(arm="L", **kw):
    return Model(Config(arm=arm, n_hh=kw.pop("n_hh", N), years=kw.pop("years", Y), seed=kw.pop("seed", 4), **kw)).run()


@pytest.fixture(scope="module")
def armL():
    return run("L")


def test_ledgers_close_with_lords(armL):
    for k, v in armL.ledger_res.items():
        assert v <= TOL, (k, v)


@pytest.mark.parametrize("arm", ["0", "a", "d", "ad"])
def test_ledgers_close_each_arm(arm):
    m = run(arm, years=80)
    assert max(m.ledger_res.values()) <= TOL, m.ledger_res


def test_KG0_arm0_no_takeoff():
    """KG-0 [U]: arm (0) has no competitive allocation and must give zero take-off (§1.8)."""
    m = run("0", years=200)
    s = m.series()
    assert (s["leases_comp"] == 0).all()
    assert not O.classify(s, m.p)["takeoff"]


def test_reachability_constructed_world():
    """Reachability [U]: the classifier fires when every holding is a competitive lease worked with enough wage
    labour, and not when every holding is customary (R2-N2)."""
    m = Model(Config(arm="L", n_hh=300, years=1, seed=1))
    P = m.P
    farm = P.use != USE_WASTE
    P.status[farm] = ST_LEASE_COMP
    share = I.market_allocated_area(m) / (P.area * farm).sum()
    assert share > 0.99
    p = m.p
    yrs = int(p.takeoff_years) + 10
    fire = O.classify({"mkt_land": np.full(yrs, share), "wage_share": np.full(yrs, 0.3)}, p)
    assert fire["takeoff"]
    P.status[farm] = ST_CUSTOMARY
    share0 = I.market_allocated_area(m) / (P.area * farm).sum()
    none = O.classify({"mkt_land": np.full(yrs, share0), "wage_share": np.full(yrs, 0.3)}, p)
    assert not none["takeoff"]


def test_P1_missing_condition_no_competitive_leases():
    """P-1 [U]: with any condition missing there are no competitive leases: no market-dependent households,
    fewer than two possible bidders, or no plots offered (arm 0)."""
    no_comp = run("L", years=40, overrides={"a0": -60.0, "a1": 0.0, "a2": 0.0, "a3": 0.0}).series()
    one_bidder = run("L", years=40, overrides={"K_bid": 1.0}).series()
    no_offer = run("0", years=40).series()
    for s in (no_comp, one_bidder, no_offer):
        assert s["leases_comp"].max() == 0


def test_TS_tenure_status_not_cohesion():
    """TS [U]: with status held at serf, reversal (binding) happens at low and high C_l; flight is higher at
    low C_l (B76 p. 26 n. 32)."""
    out = {}
    for c in (0.2, 0.8):
        m = Model(Config(arm="L", n_hh=N, years=100, seed=9, overrides={"C_l": c, "labour_service_en": 1.0}))
        m.run()
        s = m.series()
        out[c] = (s["bindings"].sum(), s["flights"].sum())
    assert out[0.2][0] > 0 and out[0.8][0] > 0
    assert out[0.2][1] > out[0.8][1]


def test_arm_isolation_enclosure_touches_nothing_before_its_year():
    yr = 60
    L = run("L", years=yr, overrides={"enclosure_year": float(yr + 10)}).series()
    d = run("d", years=yr, overrides={"enclosure_year": float(yr + 10)}).series()
    for k in ("pop", "mkt_land", "pg_nom"):
        assert np.array_equal(L[k], d[k], equal_nan=True), k


def test_UA_rescaling_invariance():
    a = run("L", years=60).series()
    b = run("L", years=60, ua_scale=32.0).series()
    for k in ("pop", "mkt_land", "wage_real", "rent_acre"):
        assert np.allclose(a[k], b[k], rtol=1e-9, atol=1e-9, equal_nan=True), k


def test_stub_swap_ledgers_close():
    """Stub swap [U]: with the 1a.2 price stub (no price movement) or the live market, ledgers close."""
    for live in (False, True):
        m = run("L", years=60, market_live=live)
        assert max(m.ledger_res.values()) <= TOL


def test_real_dues_erode_under_inflation():
    """1a.3 done criterion: fixed nominal dues lose real value as P_t rises."""
    lo = run("0", years=100, overrides={"pi_mu_quiet": 0.0, "pi_mu_high": 0.0, "pi_sd": 0.0}).series()
    hi = run("0", years=100, overrides={"pi_mu_quiet": 0.02, "pi_mu_high": 0.02, "pi_sd": 0.0}).series()
    assert hi["dues_real_acre"][-10:].mean() < lo["dues_real_acre"][-10:].mean()


def test_withholding_and_flight_logged():
    # D-21: with dues following demand, lords levy only when short, so withholding may not occur in a
    # given run; the withholding mechanism itself is tested with fixed (non-demand) dues
    s = run("L", demand_extraction=False).series()
    assert s["withholds"].sum() > 0 and s["flights"].sum() > 0


@pytest.mark.xfail(reason="fertility-niches: with lords spending what they extract (D-3) and marriage limited by "
                   "niches, peak density no longer falls with extraction (ratios 0.96-1.13 over seeds 0-5). "
                   "A model result to report, not a bug to tune away.", strict=False)
def test_F2_extraction_lowers_density():
    """F2 [U]: higher extraction, lower population density at the crisis (peak).
    Since D-3 lords spend what they extract, so the effect is smaller (≈3%) and one seed can reverse it;
    the test pools seeds 0-5 (D-3; seed 5 alone reverses)."""
    lo = [run("0", years=150, seed=s, plague=False, extraction_mult=0.5).series()["pop"][50:].max() for s in range(6)]
    hi = [run("0", years=150, seed=s, plague=False, extraction_mult=2.0).series()["pop"][50:].max() for s in range(6)]
    assert np.sum(hi) < np.sum(lo)


def test_rent_wage_defined_every_year_with_leases(armL):
    s = armL.series()
    has = s["leases_comp"] > 0
    assert np.isfinite(s["rent_wage"][has]).all() and (s["wage_real"] > 0).all()
