"""Post-plague diagnostic: land price, wages and who gets them, landed peasants, plague persistence, replacement."""
import pathlib, pickle, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.model import Model, Config  # noqa: E402
from terra2.state import ST_VACANT, USE_WASTE, ST_LEASE_COMP, ST_LEASE_NEG  # noqa: E402

RES = pathlib.Path(__file__).resolve().parents[1] / "results"
SRC = sys.argv[1] if len(sys.argv) > 1 else "vw_lordsales"
OUT = sys.argv[2] if len(sys.argv) > 2 else "postplague_diag"
D = pickle.load((RES / f"{SRC}.pkl").open("rb"))


def med(x, a, b):
    x = np.asarray(x, float)[a:b]
    x = x[np.isfinite(x)]
    return float(np.median(x)) if x.size else np.nan


rs = [r for r in D["prior"] if r.get("ok")]
pick = [r["job"]["seed"] for r in rs if 2.9 <= med(r["burn_yield_seed"], -10, None) <= 4.5
        and np.min(r["burn_pop"]) / r["pop_start"] >= 0.2][:10]
jobs = [("prior", s, dict(D["draws"][s])) for s in pick] + [("centre", s, {}) for s in range(4)]


def stats(m):
    H, P = m.H, m.P
    al = np.flatnonzero(H.alive[:H.n])
    pers = H.persons()[al].astype(float)
    land = m.held_area[al] > 0
    wage_inc = m.hired_out[al] * m.wage
    own = np.maximum(m.harvest[al] - m.seed_need[al], 0.0)
    ara = P.use != USE_WASTE
    lease = (P.status == ST_LEASE_COMP) & ara
    sh = 1 - m.consumed[al] / np.maximum(m.need_year[al], 1e-9)
    hold_ac = m.held_area[al][land]
    bs = np.array(m.bid_stats[-200:]) if m.bid_stats else np.zeros((0, 2))
    d = getattr(m, "dstats", {})
    fs = getattr(m, "form_stats", (0, 0, 0))
    return dict(
        pop=pers.sum(), births=d.get("births", 0) - d.get("infant", 0), d_base=d.get("base", 0) + d.get("infant", 0),
        d_famine=d.get("famine", 0), d_plague=d.get("plague", 0), plague_m=m.plague_m,
        form_niche=fs[0], form_wage=fs[1], form_celib=fs[2], niche_avail=getattr(m, "niche_avail", np.nan),
        wage_opp=getattr(m, "wage_opp", np.nan), cands=float(H.cands[al].sum()),
        landless_pers=float(pers[~land].sum() / max(pers.sum(), 1)),
        hh_hiring_out=float((m.hired_out[al] > 0).mean()), pers_in_wage_hh=float(pers[m.hired_out[al] > 0].sum() / max(pers.sum(), 1)),
        wage_inc_share=float(wage_inc.sum() / max(wage_inc.sum() + own.sum(), 1e-9)),
        wage_real=float(m.wage), rent_acre_comp=float((P.rent * lease).sum() / max((P.area * lease).sum(), 1e-9)),
        rent_acre_all=float((P.rent * (lease | ((P.status == ST_LEASE_NEG) & ara))).sum()
                            / max((P.area * (lease | ((P.status == ST_LEASE_NEG) & ara))).sum(), 1e-9)),
        auction_rent=float(bs[:, 1].mean()) if bs.size else np.nan, auction_bidders=float(bs[:, 0].mean()) if bs.size else np.nan,
        vacant_share=float(((P.status == ST_VACANT) & ara).sum() / max(ara.sum(), 1)),
        neg_share=float(((P.status == ST_LEASE_NEG) & ara).sum() / max(ara.sum(), 1)),
        acres_per_holder=float(hold_ac.mean()) if hold_ac.size else np.nan,
        acres_per_person=float(P.area[ara].sum() / max(pers.sum(), 1)),
        hungry_holders=float((sh[land] > 0.1).mean()) if land.any() else np.nan,
        hungry_landless=float((sh[~land] > 0.1).mean()) if (~land).any() else np.nan,
        output_pc=float(m.flow["harvest"] / max(pers.sum(), 1)), consumed_pc=float(m.flow["consumed"] / max(pers.sum(), 1)),
        spoiled=float(m.flow["spoiled"]), stocks=float(H.grain[al].sum() + m.Lr.grain.sum()),
        marr_age=float(getattr(m, "marr_age_obs", [np.nan])[0]),
        debt=float(H.debt[al].sum()), sown=float(m.A_win[al].sum() + m.A_spr[al].sum()))


def run(job):
    kind, s, ov = job
    m = Model(Config(arm="a", corner="en", n_hh=1000, years=600, seed=s, overrides=ov))
    rows = []
    for _ in range(600):
        m.step()
        rows.append(stats(m))
        if rows[-1]["pop"] < 1:
            break
    ev = [e for e in m.events if e[1] in ("pandemic", "plague")]
    return dict(kind=kind, seed=s, pop_start=m.pop_start, pop0=m.pop0, rows=rows, events=ev)


if __name__ == "__main__":
    from multiprocessing import get_context
    with get_context("fork").Pool(2) as pool:
        out = pool.map(run, jobs)
    pickle.dump(out, (RES / f"{OUT}.pkl").open("wb"))
    print("done", len(out))
