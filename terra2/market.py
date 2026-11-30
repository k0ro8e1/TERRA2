"""Posted-price markets (spec v1.2 §1.10).

* **Labour session** (each peak sub-window, and once per slack quarter): employers post vacancies up to their
  grain budget at the posted wage; workers supply their surplus days; trade at the posted wage with pro-rata
  rationing; the wage then moves by the excess-demand rule with speed λ_p, floored at the slack wage.
  Harvest wages (Q3) are paid out of the crop, so they are settled after the harvest.
* **Goods session** (each quarter, twice in Q3): a barter of surplus grain for cloth at posted prices. A
  household's budget is the value of what it sells in the session, so budgets balance by construction.
  Prices then move by excess demand and are renormalised so that the Laspeyres index of real prices is 1;
  nominal prices are real × P_t (the UA price level).
"""
from __future__ import annotations

import numpy as np

from .register import CONST
from . import town as _town

EPS = CONST["eps"]
from .state import RULE_COMP

Q = CONST["quarters"]
Q3 = CONST["Q3"]
PEAK = (CONST["Q4"], CONST["Q2"], CONST["Q3"])


def slack_wage(m):
    """Grain value of a day's cloth-making: the second-good labour product (§1.10)."""
    return m.pc / m.pg / m.p.second_good_labour


def _adjust(m, price, excess, supply, key):
    p = m.p
    if not m.cfg.market_live:
        return price
    bar = m.__dict__.setdefault(key, max(supply, EPS))
    m.__dict__[key] = bar + p.gamma_e * (supply - bar)
    chg = p.lambda_p * excess / max(supply, p.s_min * m.__dict__[key], EPS)
    return price * (1.0 + float(np.clip(chg, -p.c_max, p.c_max)))


_ORDER = (CONST["Q4"], CONST["Q1"], CONST["Q2"], CONST["Q3"])
QUARTERS_TO_HARVEST = {q: len(_ORDER) - 1 - i for i, q in enumerate(_ORDER)}


def labour_session(m, alive, hh_def, lord_def, supply, q, mv_h=None, mv_l=None):
    """Returns (days hired by each household, days hired by each lord, days supplied by each household).
    Vacancies are posted only while the expected marginal yield of a day (mv) covers the wage, and only up
    to the grain left after food for the quarters until harvest (§1.10)."""
    H, p = m.H, m.p
    peak = q in PEAK
    w = m.wage if peak else slack_wage(m)
    later = q == Q3
    exp_h = m.expected_harvest_hh[alive] if later else 0.0
    exp_l = m.expected_harvest_l if later else 0.0
    food = p.basket_grain * m._ae(alive) * QUARTERS_TO_HARVEST[q] / Q
    budget_h = np.maximum(H.grain[alive] + exp_h - m.wage_bill_hh[alive] - food, 0.0)
    lfood = p.basket_grain * p.lord_maint * QUARTERS_TO_HARVEST[q] / Q
    budget_l = np.maximum(m.Lr.grain + exp_l - m.wage_bill_l - lfood, 0.0)
    want_h = np.where(mv_h >= w, np.maximum(hh_def, 0.0), 0.0) if mv_h is not None else np.maximum(hh_def, 0.0)
    want_l = np.where(mv_l >= w, np.maximum(lord_def, 0.0), 0.0) if mv_l is not None else np.maximum(lord_def, 0.0)
    vac_h = np.minimum(want_h, budget_h / max(w, EPS))
    vac_l = np.minimum(want_l, budget_l / max(w, EPS)) if m.lords_on else np.zeros_like(lord_def)
    # supply: households whose reservation wage is at or below the posted wage (§1.10). At peaks the
    # reservation is the own-plot average product of a day plus the risk premium; it is zero in slack
    # windows, for the landless and for hungry households.
    if peak:
        resv = (1.0 + p.r_risk) * H.income[alive]
        resv = np.where((m.held_area[alive] <= 0) | (H.cover[alive] < p.theta_h), 0.0, resv)
    else:
        resv = np.zeros(alive.size)
    willing = resv <= w
    sup = np.where(willing, np.maximum(supply, 0.0), 0.0)
    V = vac_h.sum() + vac_l.sum()
    S = sup.sum()
    hired = min(V, S)
    ef = hired / V if V > 0 else 0.0
    wf = hired / S if S > 0 else 0.0
    hh_hired, l_hired, supplied = vac_h * ef, vac_l * ef, sup * wf
    pay_h, pay_l, earn = hh_hired * w, l_hired * w, supplied * w
    if later:   # harvest wages come out of the crop
        m.wage_bill_hh[alive] += pay_h
        m.wage_bill_l += pay_l
        m.wage_due[alive] += earn
    else:
        H.grain[alive] -= pay_h
        m.Lr.grain -= pay_l
        m.Lr.wage_paid += pay_l
        H.grain[alive] += earn
    m.L.coupling.record(hired, w * m.pg * m.P_level, hired * w * m.pg * m.P_level)
    if peak:
        # floor: the mean reservation wage of suppliers. They supply only after their own crop work is
        # done, so their own-plot marginal return is zero and the floor is (1 + r_risk) × 0, kept
        # strictly positive for the arithmetic (spec §1.10).
        all_sup = np.maximum(supply, 0.0)
        floor = float((resv * all_sup).sum() / all_sup.sum()) if all_sup.sum() > 0 else 0.0
        new = _adjust(m, m.wage, V - S, S, "_Sbar_lab")
        m.wage = max(new, floor, m.w0 * CONST["tiny"])
    m.lab_stats.append((q, V, S, w))
    return hh_hired, l_hired, supplied


def settle_harvest_wages(m, alive):
    """Harvest wages are paid out of the crop. An employer pays at most the grain it holds after the
    harvest; workers share what was actually paid, pro rata to the days they worked."""
    H = m.H
    bill_h = m.wage_bill_hh[alive]
    paid_h = np.minimum(bill_h, np.maximum(H.grain[alive], 0.0))
    paid_l = np.minimum(m.wage_bill_l, np.maximum(m.Lr.grain, 0.0))
    H.grain[alive] -= paid_h
    m.Lr.grain -= paid_l
    m.Lr.wage_paid += paid_l
    due = m.wage_due[alive]
    tot_due, tot_paid = due.sum(), paid_h.sum() + paid_l.sum()
    if tot_due > 0:
        H.grain[alive] += due * (tot_paid / tot_due)
    m.unpaid_wages = float(tot_due - tot_paid)
    m.wage_due[alive] = 0.0
    m.wage_bill_hh[alive] = 0.0
    m.wage_bill_l[:] = 0.0


def cloth_want(m, alive):
    """Annual composite want (audit-fixes #14): the composite takes the budget share s of income (Cobb-Douglas),
    with income at least the basket (the old fixed want is the floor). Income is last year's net crop plus wage
    earnings, in grain. So demand rises with income (Engel) and falls with the composite's relative price."""
    p, H = m.p, m.H
    s = p.second_good_share
    basket = p.basket_grain * m._ae(alive)
    y = np.maximum(H.yinc[alive], basket / (1.0 - s))
    return s * y * m.pg / m.pc


def lord_cloth_want(m):
    p = m.p
    s = p.second_good_share
    return s / (1.0 - s) * p.basket_grain * p.lord_maint * m.pg / m.pc * np.ones(max(m.n_lords, 1))


def _outside(m, alive, og_h, oc_h, og_l, oc_l):
    """Island valve: offers left unmatched inside the region trade with an outside market at the t = 0
    relative price (grain 1, cloth pc0), less transport cost each way. Cloth goes out for grain; grain goes out
    for cloth. Value offers are at internal prices and converted to quantities first."""
    H, p = m.H, m.p
    k = (1.0 - p.trade_cost) / (1.0 + p.trade_cost)
    pg, pc, pcw = m.pg, m.pc, getattr(m, "pc_world", m.pc0)
    cloth_out_h, cloth_out_l = oc_h / pc, oc_l / pc
    grain_out_h, grain_out_l = og_h / pg, og_l / pg
    gi_h, gi_l = cloth_out_h * pcw * k, cloth_out_l * pcw * k
    ci_h, ci_l = grain_out_h / pcw * k, grain_out_l / pcw * k
    H.cloth[alive] += ci_h - cloth_out_h
    H.grain[alive] += gi_h - grain_out_h
    m.Lr.cloth += ci_l - cloth_out_l
    m.Lr.grain += gi_l - grain_out_l
    f = m.flow
    f["grain_in"] += gi_h.sum() + gi_l.sum()
    f["grain_out"] += grain_out_h.sum() + grain_out_l.sum()
    f["cloth_in"] += ci_h.sum() + ci_l.sum()
    f["cloth_out"] += cloth_out_h.sum() + cloth_out_l.sum()


def discretionary(m, alive):
    """Income left after the basket and the composite's budget share (grain a year)."""
    p, H = m.p, m.H
    return np.maximum(H.yinc[alive] * (1.0 - p.second_good_share) - p.basket_grain * m._ae(alive), 0.0)


def ale_want(m, alive):
    """D-11: grain a household wants for ale in a year. Food satiates at the basket; drink takes the income left
    after the basket and the composite, up to ale_max per adult equivalent."""
    return np.minimum(m.p.ale_max * m._ae(alive), discretionary(m, alive))


def reserve(m, alive):
    """Grain held back before selling: basket reserve by rule set, next year's seed, obligations due, and the
    year's ale (D-11)."""
    H, p = m.H, m.p
    yrs = np.where(H.rule[alive] == RULE_COMP, p.reserve_competitive, p.reserve_subsistence)
    need = p.basket_grain * m._ae(alive) * yrs
    return need + m.seed_need[alive] + H.owed_rent[alive] + H.owed_ua[alive] / max(m.pg * m.P_level, EPS) \
        + ale_want(m, alive)


def lord_reserve(m):
    """Grain a lord holds back: a year's household maintenance, demesne seed and last year's wage bill. Before
    the wage bill is known (first year) the whole stock is held."""
    p = m.p
    if m.Lr.wage_last is None:
        return m.Lr.grain.copy()
    return p.basket_grain * p.lord_maint + (m.D_win + m.D_spr) * p.seed_per_acre + m.Lr.wage_last + m.Lr.outlay


def food_target(m, alive):
    """Grain a household needs to hold now: food until the next harvest, next year's seed once the harvest is
    in, and obligations owed. Below it a household is short of food."""
    H, p = m.H, m.p
    left = max(getattr(m, "sessions_left", 1) - 1, 0)          # quarters of consumption before the next harvest
    seed = m.seed_need[alive] if left >= Q else 0.0
    return p.basket_grain * m._ae(alive) * left / Q + seed + H.owed_rent[alive] \
        + H.owed_ua[alive] / max(m.pg * m.P_level, EPS)


def goods_session(m, alive):
    """audit-fixes (#1, #14): food comes first and surplus has an outlet.
    * Composite above a household's want is offered for grain at any price, so supply rises with its price.
    * A household short of food (grain below food_target) also offers composite within its want, as far as the
      shortfall: food first.
    * A household above its reserve offers surplus grain for its composite want, which rises with income.
    (A version in which only needy households sold composite had both offers fixed in grain value, so no
    relative price could clear the market and pc/pg ran away; rejected.)"""
    H, p = m.H, m.p
    pg, pc = m.pg, m.pc
    res = reserve(m, alive)
    surplus = np.maximum(H.grain[alive] - res, 0.0)
    want = cloth_want(m, alive)
    cw = np.maximum(want - H.cloth[alive], 0.0)
    # value of grain offered: the composite want at once; under the open economy the rest of the surplus too,
    # spread over the sessions left (D-17: grain above the reserve only spoils, the composite keeps, so surplus
    # is turned into composite; what the region cannot absorb clears abroad)
    og_h = np.minimum(surplus * pg, cw * pc)
    if m.cfg.open_economy:
        og_h = np.maximum(og_h, surplus * pg / max(getattr(m, "sessions_left", 1), 1))
    short = np.maximum(food_target(m, alive) - H.grain[alive], 0.0)
    cloth = np.maximum(H.cloth[alive], 0.0)
    # composite above the want has only exchange value, so it is offered at any price (supply rises with pc);
    # a household short of food offers composite within its want too, as far as the shortfall
    # D-14: with the world market bounding prices, a household offers composite for grain only as far as it
    # wants grain: all of it if short of food (food first), else composite above its want up to its reserve
    # shortfall. Grain beyond the reserve only spoils, so no one buys it; unsold composite is kept (it does not
    # spoil) and unmatched offers clear abroad.
    oc_h = np.where(short > 0, np.minimum(cloth * pc, short * pg),
                    np.minimum(np.maximum(cloth - want, 0.0) * pc, np.maximum(res - H.grain[alive], 0.0) * pg))
    if m.lords_on and m.cfg.lord_spend:
        # D-3: lords' income is rent, not their own produce; stored grain only spoils, so grain above the
        # reserve is spent on the composite, spread evenly over the sessions left before the next harvest.
        # Their composite is consumed, not resold.
        lsur = np.maximum(m.Lr.grain - lord_reserve(m), 0.0)
        spend = lsur / max(getattr(m, "sessions_left", 1), 1)
        # D-16: lords spend across goods: imports bought abroad with grain, building and service paid as wages,
        # the rest on the composite
        imp = spend * p.lord_share_import * (1.0 if m.cfg.open_economy else 0.0)
        svc = spend * p.lord_share_service
        m.Lr.grain -= imp
        m.flow["imports"] = m.flow.get("imports", 0.0) + float(imp.sum())
        m.flow["grain_out"] += float(imp.sum())
        m.Lr.outlay += svc
        og_l = (spend - imp - svc) * pg
        oc_l = np.zeros_like(og_l)
    elif m.lords_on:
        lres = p.basket_grain * p.lord_maint + (m.D_win + m.D_spr) * p.seed_per_acre
        lsur = np.maximum(m.Lr.grain - lres, 0.0)
        lcw = np.maximum(lord_cloth_want(m) - m.Lr.cloth, 0.0)
        og_l = np.minimum(lsur * pg, lcw * pc)
        oc_l = np.maximum(m.Lr.cloth - lord_cloth_want(m), 0.0) * pc
    else:
        og_l = oc_l = np.zeros(max(m.n_lords, 1))
    town = getattr(m, "T", None)
    og_t, oc_t = (_town.offers(m) if town is not None else (0.0, 0.0))
    OG, OC = og_h.sum() + og_l.sum() + og_t, oc_h.sum() + oc_l.sum() + oc_t
    T = min(OG, OC)
    fg = T / OG if OG > 0 else 0.0
    fc = T / OC if OC > 0 else 0.0
    # grain flows from grain offerers to cloth offerers; cloth the other way
    H.grain[alive] += (-og_h * fg + oc_h * fc) / pg
    H.cloth[alive] += (og_h * fg - oc_h * fc) / pc
    m.Lr.grain += (-og_l * fg + oc_l * fc) / pg
    m.Lr.cloth += (og_l * fg - oc_l * fc) / pc
    if town is not None:
        _town.settle(m, og_t, oc_t, fg, fc)
    m.L.coupling.record(T / pg, pg * m.P_level, T * m.P_level)
    if m.cfg.trade_valve or m.cfg.open_economy:
        _outside(m, alive, og_h * (1.0 - fg), oc_h * (1.0 - fc), og_l * (1.0 - fg), oc_l * (1.0 - fc))
    # excess demand for grain = cloth offered for grain − grain offered for cloth (in grain units)
    Sg, Dg = OG / pg, OC / pg
    Sc, Dc = OC / pc, OG / pc
    m.trade_stats.append((m.year, m.quarter, Sg, Dg, T / pg, pg))
    if m.cfg.market_live:
        npg = _adjust(m, pg, Dg - Sg, Sg, "_Sbar_g")
        npc = _adjust(m, pc, Dc - Sc, Sc, "_Sbar_c")
        idx = m.wg_weight * npg + m.wc_weight * npc
        m.pg, m.pc = npg / idx, npc / idx
        if m.cfg.open_economy:
            from . import external
            external.clamp_prices(m)
