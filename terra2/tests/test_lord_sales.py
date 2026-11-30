"""D-3: lords spend grain above their reserve; grain loans keep the claims ledger closed."""
import numpy as np

from terra2 import credit
from terra2.model import Model, Config


def _run(**kw):
    m = Model(Config(arm="a", corner="en", n_hh=300, years=40, seed=3, **kw))
    m.run()
    return m


def test_loans_close_and_stay_non_negative():
    m = _run()
    H = m.H
    live = np.flatnonzero(H.alive[: H.n])
    assert credit.residual(m) < 1e-9
    assert H.debt[live].min() >= 0 and H.credit[live].min() >= 0 and m.Lr.credit.min() >= 0
    assert H.grain[live].min() > -1e-9
    assert all(v <= 1e-9 for v in m.ledger_res.values())


def test_lord_spending_lowers_lord_stocks():
    on, off = _run(), _run(lord_spend=False, credit=False)
    assert on.Lr.grain.sum() < off.Lr.grain.sum()
