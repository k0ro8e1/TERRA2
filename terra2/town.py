"""Towns and closed internal migration (D-13, branch `towns-migration`).

The region has one aggregate town inside it.
* **People.** It starts at `urban_share` of the region's population. Its crude birth rate is the countryside's ×
  `urban_fert`; its death rate is the countryside's background rate plus `urban_excess_death` (the urban
  graveyard), plus plague and famine.
* **Work.** Townspeople make the composite (crafts) all year: `town_days` working days per worker, at the rural
  composite technique × `urban_prod`. From D-15 they buy wool from the countryside, at export parity, which
  saves labour.
* **Trade.** The town buys its grain in the region's goods market with what it makes, by the same rules as a
  household: food first, composite above its want offered at any price. Its grain spoils like anyone's.
* **Closed internal migration.** Each year rural candidates not in service move to the town at a rate that
  rises with the town's output per worker over the countryside's income per worker (net crop plus wages, over
  all rural workers) (`mig_resp` × the relative gap).
  When the countryside pays better, townspeople move back as candidates in rural households, landless ones
  first. These flows are recorded in the population ledger as internal moves (category ↔ "town"), separate from
  the exogenous immigration and emigration switch (`migration_valve`, `migr_in` / `migr_out`).
"""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np

from .register import CONST

EPS = CONST["eps"]
Q = CONST["quarters"]
TOWN = "town"


def init_town(m):
    p, H = m.p, m.H
    rural = float(H.persons()[H.alive[: H.n]].sum())
    pop = int(round(p.urban_share / (1.0 - p.urban_share) * rural))
    m.T = SimpleNamespace(pop=pop, grain=p.basket_grain * pop * 0.5, cloth=0.0, made_val=0.0, births=0.0,
                          deaths=0.0, mig_in=0.0, mig_out=0.0, cover=1.0, y_u=0.0, y_r=0.0)


def _ratios(m):
    """The countryside's workers and adult equivalents per person, cached for the quarter (speed)."""
    key = (m.year, getattr(m, "quarter", None), m.H.n)
    c = getattr(m, "_town_ratio_cache", None)
    if c is None or c[0] != key:
        H = m.H
        live = np.flatnonzero(H.alive[: H.n])
        pers = max(float(H.persons()[live].sum()), 1.0)
        c = (key, float(m._workers(live).sum()) / pers, float(m._ae(live).sum()) / pers)
        m._town_ratio_cache = c
    return c[1], c[2]


def _workers(m):
    """Working townspeople: the countryside's ratio of workers to persons."""
    return m.T.pop * _ratios(m)[0]


def _ae(m):
    return m.T.pop * _ratios(m)[1]


def ale_want(m):
    """D-14: the town's year of ale, by the household rule (D-11): income left after the basket and the
    composite share, up to ale_max per adult equivalent. Income: last year's composite sold plus used."""
    p, T = m.p, m.T
    y = getattr(T, "y_u", 0.0) * _workers(m)
    disc = max(y * (1.0 - p.second_good_share) - p.basket_grain * _ae(m), 0.0)
    return min(p.ale_max * _ae(m), disc)


def produce(m):
    """A quarter's craft output."""
    p, T = m.p, m.T
    days = max(_workers(m) * p.town_days / Q - ale_want(m) * p.brew_days_bu / Q, 0.0)   # D-18: brewing
    # D-15: wool saves labour (D-1); the rest of the days make the composite from labour alone
    lab_w = p.second_good_labour * (1.0 - p.wool_saving)
    units_w = min(getattr(T, "wool", 0.0) / p.wool_per_cloth, days / lab_w)
    T.wool = getattr(T, "wool", 0.0) - units_w * p.wool_per_cloth
    made = (units_w + (days - units_w * lab_w) / p.second_good_labour) * p.urban_prod
    T.cloth += made
    m.flow["cloth_made"] += made


def offers(m):
    """Town offers for the goods session: (grain value offered, composite value offered)."""
    p, T = m.p, m.T
    left = max(getattr(m, "sessions_left", 1) - 1, 0)
    need = p.basket_grain * _ae(m) * left / Q
    reserve = p.basket_grain * _ae(m) * p.reserve_subsistence + ale_want(m)   # D-14: a year's food and ale
    s = p.second_good_share
    want = s / (1.0 - s) * p.basket_grain * _ae(m) * m.pg / m.pc
    short = max(need - T.grain, 0.0)
    # composite is sold for grain only as far as grain is wanted: food first, then up to the reserve
    oc = min(max(T.cloth, 0.0) * m.pc, short * m.pg) if short > 0 else \
        min(max(T.cloth - want, 0.0) * m.pc, max(reserve - T.grain, 0.0) * m.pg)
    og = min(max(T.grain - reserve, 0.0) * m.pg, max(want - T.cloth, 0.0) * m.pc)
    return og, oc


def settle(m, og, oc, fg, fc):
    T = m.T
    T.grain += (-og * fg + oc * fc) / m.pg
    T.cloth += (og * fg - oc * fc) / m.pc
    T.sold_val = getattr(T, "sold_val", 0.0) + oc * fc / m.pg          # D-14: income is what is sold


def export_surplus(m):
    """D-19: the town is a trading node. Composite beyond its want and a quarter's working stock is sold abroad
    at the world price less the wedge, and the proceeds are spent on imports (merchandise, wine, fish), which the
    town consumes. So it earns from all it makes, not only from what the countryside takes."""
    p, T = m.p, m.T
    if not m.cfg.open_economy:
        return
    s = p.second_good_share
    want_q = s / (1.0 - s) * p.basket_grain * _ae(m) * m.pg / m.pc / Q
    x = max(T.cloth - 2 * want_q, 0.0)
    if x <= 0:
        return
    T.cloth -= x
    m.flow["cloth_out"] += x
    T.sold_val = getattr(T, "sold_val", 0.0) + x * m.pc_world * (1.0 - p.trade_cost)
    m.flow["imports_town"] = m.flow.get("imports_town", 0.0) + x * m.pc_world * (1.0 - p.trade_cost)


def consume(m):
    p, T = m.p, m.T
    need = p.basket_grain * _ae(m) / Q
    eat = min(max(T.grain, 0.0), need)
    T.grain -= eat
    T.eaten = getattr(T, "eaten", 0.0) + eat
    T.need = getattr(T, "need", 0.0) + need
    m.flow["consumed"] += eat
    ale = min(ale_want(m) / Q, max(T.grain - need, 0.0))
    T.grain -= ale
    m.flow["ale"] += ale
    s = p.second_good_share
    use = min(max(T.cloth, 0.0), s / (1.0 - s) * p.basket_grain * _ae(m) * m.pg / m.pc / Q)
    T.cloth -= use
    m.flow["cloth_used"] += use
    sp = max(T.grain, 0.0) * p.spoilage / Q
    T.grain -= sp
    m.flow["spoiled"] += sp


def demography(m):
    """Annual: births, deaths (urban excess, plague, famine)."""
    p, T, rng = m.p, m.T, m.rng["demography"]
    T.cover = getattr(T, "eaten", 0.0) / max(getattr(T, "need", 0.0), EPS)
    T.eaten = T.need = 0.0
    d = getattr(m, "dstats", None)
    H = m.H
    rural = max(float(H.persons()[H.alive[: H.n]].sum()), 1.0)
    cbr = (d["births"] - d["infant"]) / rural if d else 0.0
    cdr = (d["base"] + d["infant"]) / rural if d else 0.0
    b = int(rng.poisson(max(cbr * p.urban_fert * T.pop, 0.0)))
    pr = 1.0 - (1.0 - min(cdr + p.urban_excess_death, 1.0)) * (1.0 - getattr(m, "plague_m", 0.0)) \
        * (1.0 - p.famine_slope * max(0.0, 1.0 - T.cover))
    dth = int(rng.binomial(T.pop, float(np.clip(pr, 0.0, 1.0))))
    T.pop += b - dth
    T.births, T.deaths = float(b), float(dth)


def migrate(m, alive):
    """Annual closed internal migration between the countryside and the town."""
    from .institutions import take_cands
    from .state import POP_CATEGORIES, CAT_LANDLESS
    p, T, H, rng = m.p, m.T, m.H, m.rng["demography"]
    wt = max(_workers(m), EPS)
    # town income per worker last year, in grain: composite sold plus composite used at home (D-14: unsold
    # output is not income, so a glut does not draw migrants)
    s = p.second_good_share
    own_use = s / (1.0 - s) * p.basket_grain * _ae(m)
    T.y_u = (getattr(T, "sold_val", 0.0) + own_use) / wt
    T.sold_val = 0.0
    # the countryside's income per worker: net crop plus wages, over all rural workers (its average product);
    # a migrant compares like with like (the town's output per worker)
    hw = m._workers(alive)
    T.y_r = float(H.yinc[alive].sum() / max(hw.sum(), EPS))
    gap = (T.y_u - T.y_r) / max(T.y_r, EPS)
    T.mig_in = T.mig_out = 0.0
    if gap > 0:
        free = np.maximum(H.cands[alive] - H.serv[alive], 0)
        n = rng.binomial(free, min(1.0, p.mig_resp * gap))
        if n.sum():
            take_cands(m, alive, n)
            for c_from, k in zip(H.cat[alive], n):
                if k:
                    m.L.population.moves[(POP_CATEGORIES[c_from], TOWN)] += k
            T.pop += int(n.sum())
            T.mig_in = float(n.sum())
    elif gap < 0 and T.pop > 0:
        k = int(rng.binomial(T.pop, min(1.0, p.mig_resp * -gap)))
        if k:
            landless = alive[m.held_area[alive] <= 0]
            dest = rng.choice(landless if landless.size else alive, k)
            np.add.at(H.cands, dest, 1)
            np.add.at(H.cands_f, dest, rng.binomial(1, CONST["female_share"], k))
            for c_to in H.cat[dest]:
                m.L.population.moves[(TOWN, POP_CATEGORIES[c_to])] += 1
            T.pop -= k
            T.mig_out = float(k)


def buy_wool(m, offered, price):
    """D-15: the town buys wool for a year's cloth-making when a kg saves more of its labour (valued at its output
    per day) than it costs. It pays in composite."""
    p, T = m.p, m.T
    day_val = m.pc / max(m.pg, EPS) / p.second_good_labour * p.urban_prod
    value = p.second_good_labour * p.wool_saving / p.wool_per_cloth * day_val
    if price >= value:
        return 0.0
    need = _workers(m) * p.town_days / (p.second_good_labour * (1.0 - p.wool_saving)) * p.wool_per_cloth
    afford = max(T.cloth, 0.0) * m.pc / max(m.pg, EPS) / max(price, EPS)
    b = float(max(min(need - getattr(T, "wool", 0.0), offered, afford), 0.0))
    T.wool = getattr(T, "wool", 0.0) + b
    T.cloth -= b * price / max(m.pc / m.pg, EPS)
    return b
