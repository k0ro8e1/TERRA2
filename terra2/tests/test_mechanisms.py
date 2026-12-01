"""D-8 to D-12: tithe, taxation, pastoral conversion, ale, servants and sexes."""
import numpy as np

from terra2.model import Model, Config


def _run(years=40, **kw):
    m = Model(Config(arm="a", corner="en", n_hh=300, years=years, seed=5, **kw))
    m.run()
    return m


def test_sexes_stay_consistent():
    m = _run()
    H = m.H
    al = np.flatnonzero(H.alive[: H.n])
    assert (H.cands_f[al] >= 0).all() and (H.cands_f[al] <= H.cands[al]).all()
    assert (H.serv[al] <= H.cands[al]).all() and (H.serv_f[al] <= H.serv[al]).all()


def test_servants_move_board_and_labour_not_people():
    m = _run()
    H = m.H
    al = np.flatnonzero(H.alive[: H.n])
    # servant-years hosted equal servants sent out
    assert abs(H.serv_in[al].sum() - H.serv[al].sum()) < 1e-6 * max(H.serv[al].sum(), 1.0) + 1e-6
    assert all(v <= 1e-9 for v in m.ledger_res.values())


def test_tax_and_ale_are_ledgered():
    m = _run()
    s = m.series()
    assert np.nanmax(s["tax_share"]) > 0 and np.nanmax(s["ale_pc"]) > 0


def test_town_migration_is_internal_and_closed():
    m = _run(years=30)
    pop = m.L.population
    town_moves = sum(n for (f, t), n in pop.moves.items() if "town" in (f, t))
    assert pop.migr_in.get("town", 0.0) == 0.0 and pop.migr_out.get("town", 0.0) == 0.0
    assert m.T.pop > 0 and town_moves >= 0
    assert all(v <= 1e-9 for v in m.ledger_res.values())


def test_dues_do_not_exceed_lords_need():
    m = _run(years=40)
    dues, need = m.Lr.dues_after, m.Lr.dues_need
    # after remission no lord takes more in dues than its need, beyond the levy step
    assert (dues <= need * (1.0 + m.p.dues_step) * (1.0 + 1e-6) + 1e-6).all() or dues.sum() == 0
