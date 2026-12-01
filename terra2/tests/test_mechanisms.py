"""D-21 ported to audit-fixes: dues follow the lord's demand."""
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
