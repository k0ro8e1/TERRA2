"""Lords, dues, tenure, enforcement, resistance, flight, binding, lord options and enclosure (spec v1.2 §1.4-§1.8,
§1.11). Called from ``institutions``; acts on the model ``m``.
"""
from __future__ import annotations

import numpy as np

from .register import CONST
from .state import (NO_HOLDER, USE_ARABLE, USE_PASTURE, USE_WASTE, ST_SERF, ST_CUSTOMARY, ST_FREE, ST_DEMESNE,
                    ST_LEASE_NEG, ST_LEASE_COMP, ST_VACANT, FIX_FIXED, FIX_ARBITRARY, RULE_COMP, CAT_LANDLESS)
from . import leases as LS

EPS = CONST["eps"]
Q = CONST["quarters"]
PEAK_Q = (CONST["Q4"], CONST["Q2"], CONST["Q3"])
ROUTE_ARMS = ("a", "ad")
ENCLOSURE_ARMS = ("d", "ad")
LEASING_ARMS = ("L", "a", "d", "ad")
OPTIONS = ("levy", "col", "buy", "coerce", "improve", "lease")
O_LEVY, O_COL, O_BUY, O_COERCE, O_IMPROVE, O_LEASE = range(len(OPTIONS))


def _inst():
    from . import institutions as I
    return I


# ------------------------------------------------------------------ initial dues
def init_lords(m):
    P, H, p = m.P, m.H, m.p
    I = _inst()
    nl = m.n_lords
    m.Lr.F[:] = p.F_l0
    m.Lr.grain[:] = p.basket_grain * p.lord_maint
    m.Lr.recv = np.zeros(nl)
    m.Lr.rent_in = np.zeros(nl)
    m.Lr.dues_in = np.zeros(nl)
    m.Lr.services_val = np.zeros(nl)
    m.Lr.lost = []
    m.Lr.levy_age = np.zeros(nl, dtype=np.int64)
    m.Lr.levied = np.zeros(nl, dtype=bool)
    m.Lr.outlay = np.zeros(nl)
    from .church import init_church
    init_church(m)
    ara = P.use == USE_ARABLE
    y_acre = float((I.ymax_of(m) * m.ysat(P.N) * p.peasant_yield_ratio)[ara].mean())
    per_farm_acre = y_acre * (1.0 - p.fallow_share) * p.arable_share
    dues_acre = m._corner("dues") * per_farm_acre * m.cfg.extraction_mult
    if m.cfg.equalise:
        dues_acre = (p.dues_share_en + p.dues_share_fr) * 0.5 * per_farm_acre * m.cfg.extraction_mult
    m.dues_acre0 = dues_acre
    serf = P.status == ST_SERF
    cust = P.status == ST_CUSTOMARY
    free = P.status == ST_FREE
    P.dues_lab[:] = np.where(serf, dues_acre * P.area / m.w0, 0.0)
    nominal = m.pg * m.P_level
    P.dues_ua[:] = np.where(cust, dues_acre * P.area * nominal,
                            np.where(free, dues_acre / p.villein_free_rent * P.area * nominal, 0.0))
    # a customary base for every settled plot, used for allocations, negotiated leases and binding
    P.custom_ua[:] = dues_acre * P.area * nominal
    P.custom_ua[:] = np.where(free, P.dues_ua, P.custom_ua)
    m.custom_lab_acre = dues_acre / m.w0
    m.last_rent_acre = 0.0
    m.bid_stats = []
    m.enclosed_done = False
    m.enclosure_year = int(p.enclosure_year)
    H.lord[: H.n] = P.estate[np.clip(H.home[: H.n], 0, P.n - 1)]
    m.Lr.oxen = (np.bincount(P.estate, P.area * (P.status == ST_DEMESNE) * ara, nl)
                 * p.oxen_per_team / p.acres_per_team)
    update_obligations(m)


def alt_rent_acre(m):
    """audit-fixes (#4, #6): what land costs a tenant elsewhere in the region, per acre in grain: the going
    auction rent where land is let competitively, else the customary due on settled land."""
    P = m.P
    if m.arm_now in LEASING_ARMS and getattr(m, "last_rent_acre", 0.0) > 0:
        return float(m.last_rent_acre)
    nominal = max(m.pg * m.P_level, EPS)
    s = P.use != USE_WASTE
    return float(P.custom_ua[s].sum() / max(P.area[s].sum(), EPS) / nominal)


def p_enf(m):
    return m.Lr.F / (m.Lr.F + m.p.r0 * m.S_v + EPS)


def update_obligations(m):
    """Per household: annual obligations (grain-equivalent), cash share d, coerced share χ, exaction share."""
    H, P, p = m.H, m.P, m.p
    n = H.cap
    hold = P.holder >= 0
    hi = np.where(hold, P.holder, 0)
    nominal = max(m.pg * m.P_level, EPS)
    ua = np.bincount(hi, P.dues_ua * hold, n) / nominal
    rent = np.bincount(hi, P.rent * hold, n)
    lab = np.bincount(hi, P.dues_lab * hold, n) * m.wage
    weight = np.where(P.status == ST_SERF, 1.0, np.where(P.status == ST_CUSTOMARY, p.status_weight_customary, 0.0))
    lab_w = np.bincount(hi, P.dues_lab * weight * hold, n) * m.wage
    tot = ua + rent + lab
    H.obligations[:n] = tot
    H.owed_ua[:n] = np.bincount(hi, P.dues_ua * hold, n)
    H.owed_rent[:n] = rent
    H.chi[:n] = np.where(tot > 0, lab_w / np.maximum(tot, EPS), 0.0)
    H.dcash[:n] = np.where(tot > 0, (ua + rent) / np.maximum(tot, EPS), 0.0)
    bound = H.bound_until[:n] > m.year
    H.chi[:n] = np.where(bound, 1.0, H.chi[:n])
    eh = getattr(m, "expected_harvest_hh", np.zeros(0))
    exp_out = np.maximum(eh[:n] if eh.size >= n else np.zeros(n), EPS)
    m.exaction_share = np.clip(tot / exp_out, 0.0, 1.0)


# ------------------------------------------------------------------ quarterly
def services_due(m, alive, q):
    """Labour services owed this peak quarter (a third of the year's days in each peak quarter)."""
    P = m.P
    hold = P.holder >= 0
    hi = np.where(hold, P.holder, 0)
    days = np.bincount(hi, P.dues_lab * hold, m.H.cap)
    return days[alive] / len(PEAK_Q)


def compliance(m, alive):
    pe = p_enf(m)
    return (pe + (1.0 - pe) * m.p.p_u)[m.H.lord[alive]]


def services_shortfall(m, alive, left):
    """Undelivered services become arrears at the posted wage (a registered claim, L3)."""
    owed = left * m.wage
    m.H.arrears[alive] += owed
    np.add.at(m.Lr.recv, m.H.lord[alive], owed)


def enforcement_quarter(m):
    """Lords pay c_e per tenant each quarter; unpaid enforcement decays at δ_s. S_v decays toward S_v(0)."""
    P, p = m.P, m.p
    tenants = np.bincount(P.estate, (P.holder >= 0) & ((P.status == ST_SERF) | (P.status == ST_CUSTOMARY)), m.n_lords)
    cost = p.c_e * tenants
    paid = np.minimum(np.maximum(m.Lr.grain - m.Lr.outlay, 0.0), cost)
    m.Lr.outlay += paid                      # audit-fixes (#8): paid to reeves and bailiffs as service wages
    short = np.where(cost > 0, 1.0 - paid / np.maximum(cost, EPS), 0.0)
    m.Lr.F *= 1.0 - p.delta_s * short
    m.S_v += p.delta_s * (m.S_v0 - m.S_v)


def settle_obligations(m, alive):
    """At the harvest session: UA dues (as grain at the posted nominal price), rents and arrears are paid out of
    grain; shortfalls become arrears (L3). Dues are paid before anything else (§1.7)."""
    H, p = m.H, m.p
    update_obligations(m)
    nominal = max(m.pg * m.P_level, EPS)
    due = H.owed_ua[alive] / nominal + H.owed_rent[alive]
    # audit-fixes (#13): dues and rent come out of grain above the year's food and seed; a shortfall becomes
    # arrears (and, past theta_a, exit) rather than starving the tenant at once
    floor = p.basket_grain * m._ae(alive) + m.seed_need[alive]
    pay_now = np.clip(H.grain[alive] - floor, 0.0, due)
    # arrears are repaid only out of grain above the year's food and seed
    spare = np.maximum(H.grain[alive] - pay_now - floor, 0.0)
    to_arrears = np.minimum(spare, H.arrears[alive])
    pay = pay_now + to_arrears
    H.grain[alive] -= pay
    H.arrears[alive] -= to_arrears
    H.arrears[alive] += np.maximum(due - pay, 0.0)
    H.dues_paid[alive] = pay
    lords = H.lord[alive]
    np.add.at(m.Lr.grain, lords, pay)
    np.add.at(m.Lr.recv, lords, np.maximum(due - pay, 0.0) - to_arrears)
    rent_part = np.minimum(pay, H.owed_rent[alive])
    m.Lr.rent_in[:] = np.bincount(lords, rent_part, m.n_lords)
    m.Lr.dues_in[:] = np.bincount(lords, pay - rent_part, m.n_lords)


def claims_writeoff(m, hh):
    """Arrears of extinct, exiting or fleeing households are written off on both sides (L3)."""
    H = m.H
    np.subtract.at(m.Lr.recv, H.lord[hh], H.arrears[hh])
    H.arrears[hh] = 0.0
    from .credit import writeoff
    writeoff(m, hh)


def claims_residual(m):
    H = m.H
    live = np.flatnonzero(H.alive[: H.n])
    debt = float(H.arrears[live].sum())
    cred = float(m.Lr.recv.sum())
    return abs(debt - cred) / max(abs(debt) + abs(cred), 1.0)


# ------------------------------------------------------------------ annual
def annual(m):
    H, P, p = m.H, m.P, m.p
    I = _inst()
    rng = m.rng["behaviour"]
    m.counters.setdefault("sales", 0)
    update_obligations(m)
    if m.cfg.demand_extraction:
        _demand_extraction(m)
        update_obligations(m)
    _write_off_default(m)
    lost = _exits(m) + _flight(m)
    _binding(m, lost)
    offered = _succession_events(m)
    _lord_options(m)
    _withholding(m)
    offered = np.concatenate([offered, _enclosure(m), _lease_expiry(m),
                              LS.surrender(m) if m.arm_now in LEASING_ARMS else np.zeros(0, dtype=np.int64)])
    arm = m.arm_now
    vac = np.flatnonzero((P.status == ST_VACANT) & (P.use != USE_WASTE) & (P.holder == NO_HOLDER))
    if arm in LEASING_ARMS:
        offered = np.unique(np.concatenate([offered, vac, _lease_out_demesne(m)])).astype(np.int64)
        unsold = LS.auction(m, offered, "auction")
        rest = LS.negotiated(m, unsold)
        # unlet demesne returns to hand; unlet tenancies stay vacant
        P.status[rest] = np.where(P.status[rest] == ST_DEMESNE, ST_DEMESNE, ST_VACANT)
        P.holder[rest] = NO_HOLDER
        LS.distress_sales(m)
        I.subdivide_for_pending(m)
    else:
        P.status[offered] = np.where(P.status[offered] == ST_DEMESNE, ST_DEMESNE, ST_VACANT)
        I.allocate_vacant_customary(m)
    _update_chi_l(m)
    _political_accumulation(m)


def _lord_income_parts(m):
    """Per lord, last year's income other than dues, in grain: demesne net (harvest less next seed and last
    year's wage bill), rents, tithe; and dues (money dues at the current price plus labour services)."""
    P, p = m.P, m.p
    nl = m.n_lords
    seed = (m.D_win + m.D_spr) * p.seed_per_acre
    wages = m.Lr.wage_last if m.Lr.wage_last is not None else np.zeros(nl)
    demesne = np.maximum(m.Lr.harvest - seed - wages, 0.0)
    other = demesne + m.Lr.rent_in + getattr(m.Lr, "tithe_in", np.zeros(nl))
    nominal = max(m.pg * m.P_level, EPS)
    ten = (P.holder >= 0) & ((P.status == ST_SERF) | (P.status == ST_CUSTOMARY))
    dues = np.bincount(P.estate, (P.dues_ua / nominal + P.dues_lab * m.wage) * ten, nl)
    return other, dues, ten


def _demand_extraction(m):
    """D-21: extraction follows the lord's demand. A lord wants its consumption (`demand_c`, its household's
    customary level of living, fixed in grain at its starting income) plus a stock (the operating reserve: a
    year's upkeep, demesne seed and wage bill). Dues are what that demand needs beyond its other income (demesne,
    rents, tithe), split over its tenants by acreage:
    * if dues exceed the need, they are remitted at once (a lord does not take what it would only store);
    * if they fall short, the lord may levy (L-levy, which is now only of value when there is a need), against
      custom and resistance as before.
    The sourced dues share (dues_share_*) sets the starting level only; afterwards extraction is emergent."""
    from .market import lord_reserve
    p, P = m.p, m.P
    other, dues, ten = _lord_income_parts(m)
    if not hasattr(m.Lr, "demand_c"):
        m.Lr.demand_c = other + dues                         # the customary level of living, set at the start
    gap = np.maximum(lord_reserve(m) - m.Lr.grain, 0.0)
    need = np.maximum(m.Lr.demand_c + gap - other, 0.0)
    m.Lr.dues_need = need
    over = dues > need * (1.0 + p.dues_step)
    f = np.where(over & (dues > 0), need / np.maximum(dues, EPS), 1.0)
    sel = ten & over[P.estate]
    P.dues_ua[sel] *= f[P.estate[sel]]
    P.dues_lab[sel] *= f[P.estate[sel]]
    m.counters["remissions"] = m.counters.get("remissions", 0) + int(over.sum())
    m.Lr.dues_after = dues * f


def _write_off_default(m):
    H, p = m.H, m.p
    live = np.flatnonzero(H.alive[: H.n])
    w = H.arrears[live] * p.default_rate
    H.arrears[live] -= w
    np.subtract.at(m.Lr.recv, H.lord[live], w)


def _release(m, hh):
    """Plots of these households become vacant; arrears are written off."""
    P = m.P
    mine = np.isin(P.holder, hh)
    P.holder[mine] = NO_HOLDER
    P.status[mine] = np.where(P.status[mine] == ST_DEMESNE, ST_DEMESNE, ST_VACANT)
    P.rent[mine] = 0.0
    P.lease_left[mine] = 0.0
    P.dues_lab[mine] = 0.0
    P.dues_ua[mine] = np.where(P.bought[mine], 0.0, P.custom_ua[mine])
    P.bought[mine] = False
    claims_writeoff(m, hh)


def _exits(m):
    H, p = m.H, m.p
    live = np.flatnonzero(H.alive[: H.n])
    obl = np.maximum(H.obligations[live], EPS)
    out = live[(H.arrears[live] > p.theta_a * obl) & (m.held_area[live] > 0)]
    if out.size:
        _release(m, out)
        m.counters["exits"] += int(out.size)
    return list(out)


def _flight(m):
    """Tenants facing binding or excess exaction flee with probability f0 (1 − C_l) × hardship (§1.11)."""
    H, P, p, rng = m.H, m.P, m.p, m.rng["behaviour"]
    live = np.flatnonzero(H.alive[: H.n])
    hold = P.holder >= 0
    hi = np.where(hold, P.holder, 0)
    cust = (P.status == ST_SERF) | (P.status == ST_CUSTOMARY)
    over = np.bincount(hi, hold & cust & (P.dues_ua > P.custom_ua * (1.0 + p.w_star)), H.cap)[live] > 0
    bound = H.bound_until[live] > m.year
    # audit-fixes (#4): tenants also leave for better terms, not only when starving: the gain from leaving is
    # what their dues cost above land at the going rate elsewhere, as a share of their net crop
    tenant = np.bincount(hi, hold & cust, H.cap)[live] > 0
    net = np.maximum(m.expected_harvest_hh[live] - m.seed_need[live], EPS)
    gain = np.clip((H.obligations[live] - alt_rent_acre(m) * m.held_area[live]) / net, 0.0, 1.0)
    face = (over | bound | (tenant & (gain > 0))) & (m.held_area[live] > 0)
    hard = np.maximum(0.0, 1.0 - H.cover[live])
    pr = p.f0 * (1.0 - m.C_l) * np.maximum(hard, gain)
    go = live[face & (rng.random(live.size) < pr)]
    if go.size:
        _release(m, go)
        H.bound_until[go] = 0
        m.counters["flights"] += int(go.size)
    return list(go)


def _binding(m, lost):
    """After losing tenants the lord tries once per lost tenant to re-bind the household to a vacant plot on
    serf status for one generation, with P_bind = logistic(β_b (F_l − r0 S_v) + c_C C_l) (§1.4)."""
    if not lost:
        return
    H, P, p, rng = m.H, m.P, m.p, m.rng["behaviour"]
    lost = np.array(lost, dtype=np.int64)
    lost = lost[H.alive[lost]]
    if lost.size == 0:
        return
    l = H.lord[lost]
    z = p.beta_b * (m.Lr.F[l] - p.r0 * m.S_v[l]) + p.c_C * m.C_l
    pb = 1.0 / (1.0 + np.exp(-z))
    tries = lost[rng.random(lost.size) < pb]
    for h in tries:
        e = H.lord[h]
        vac = np.flatnonzero((P.status == ST_VACANT) & (P.estate == e) & (P.use != USE_WASTE))
        if vac.size == 0:
            continue
        pl = vac[0]
        P.holder[pl] = h
        P.status[pl] = ST_SERF
        P.fixity[pl] = FIX_ARBITRARY
        P.dues_lab[pl] = m.custom_lab_acre * P.area[pl]
        P.dues_ua[pl] = 0.0
        H.bound_until[h] = m.year + int(p.H_her)
        H.home[h] = P.cell[pl]
        m.counters["bindings"] += 1


def _succession_events(m):
    """Entry fines at succession; route (a) conversions of arbitrary plots to competitive leases."""
    H, P, p, rng = m.H, m.P, m.p, m.rng["behaviour"]
    heirs = getattr(m, "succeeded", np.zeros(0, dtype=np.int64))
    heirs = heirs[H.alive[heirs]] if heirs.size else heirs
    offered = []
    if heirs.size == 0:
        return np.zeros(0, dtype=np.int64)
    nominal = max(m.pg * m.P_level, EPS)
    route = m.arm_now in ROUTE_ARMS
    rent_acre = m.last_rent_acre
    chi_l = m.Lr.chi
    for h in heirs:
        pl = np.flatnonzero((P.holder == h) & ((P.status == ST_SERF) | (P.status == ST_CUSTOMARY)))
        if pl.size == 0:
            continue
        dues_v = P.dues_ua[pl] / nominal + P.dues_lab[pl] * m.wage
        arb = P.fixity[pl] == FIX_ARBITRARY
        mult = np.where(arb, p.fine_mult_arb, p.fine_mult_fixed)
        fine = float((mult * dues_v).sum())
        paid = min(max(H.grain[h], 0.0), fine)
        H.grain[h] -= paid
        m.Lr.grain[H.lord[h]] += paid
        if fine > paid:
            H.arrears[h] += fine - paid
            m.Lr.recv[H.lord[h]] += fine - paid
        if not route:
            continue
        e = H.lord[h]
        weight = np.where(P.status[pl] == ST_SERF, 1.0, p.status_weight_customary)
        exp_rent = (rent_acre if rent_acre > 0 else 0.0) * P.area[pl]
        if rent_acre <= 0:
            exp_rent = p.phi * LS.expected_plot_crop(m, pl)
        conv = arb & (weight >= p.theta_rev) & (chi_l[e] < p.theta_chi) & (exp_rent > dues_v + mult * dues_v / np.maximum(m._corner("lease_mean"), 1.0))
        court = (P.status[pl] == ST_CUSTOMARY) & (rng.random(pl.size) < m.S_v[e] * p.c_court)
        conv = conv & ~court
        if conv.any():
            c = pl[conv]
            P.holder[c] = NO_HOLDER
            P.status[c] = ST_VACANT
            P.dues_ua[c] = 0.0
            P.dues_lab[c] = 0.0
            offered.extend(c.tolist())
            m.counters["conversions"] += int(c.size)
            m.events.append((m.year, "conversion", int(c.size)))
    return np.array(offered, dtype=np.int64)


def _withholding(m):
    """Estates whose demanded dues exceed custom × (1 + w*) withhold together with probability S_v; withholding
    succeeds if the levy fails (probability 1 − P_enf). Unresisted levies become custom after custom_lag years."""
    P, p, rng = m.P, m.p, m.rng["behaviour"]
    hold = (P.holder >= 0) & ((P.status == ST_SERF) | (P.status == ST_CUSTOMARY))
    over = np.bincount(P.estate, hold & (P.dues_ua > P.custom_ua * (1.0 + p.w_star)), m.n_lords) > 0
    pe = p_enf(m)
    for e in np.flatnonzero(over):
        if rng.random() < m.S_v[e]:
            m.counters["withholds"] += 1
            if rng.random() > pe[e]:
                sel = hold & (P.estate == e)
                P.dues_ua[sel] = np.minimum(P.dues_ua[sel], P.custom_ua[sel])
                m.S_v[e] = min(1.0, m.S_v[e] + p.g_s)
                m.Lr.levy_age[e] = 0
                continue
    lev = m.Lr.levied
    m.Lr.levy_age[lev] += 1
    ripe = lev & (m.Lr.levy_age >= p.custom_lag)
    for e in np.flatnonzero(ripe):
        sel = hold & (P.estate == e)
        P.custom_ua[sel] = np.maximum(P.custom_ua[sel], P.dues_ua[sel])
        m.Lr.levied[e] = False
        m.Lr.levy_age[e] = 0


def _enclosure(m):
    """Route (d): at the drawn year, a share s_enc of each estate's customary plots, in contiguous blocks
    nearest the manor, becomes demesne offered on competitive leases. Holders keep herd and grain."""
    P, p = m.P, m.p
    if m.arm_now not in ENCLOSURE_ARMS or m.enclosed_done or m.year < m.enclosure_year:
        return np.zeros(0, dtype=np.int64)
    m.enclosed_done = True
    out = []
    for e in range(m.n_lords):
        c = np.flatnonzero((P.estate == e) & ((P.status == ST_CUSTOMARY) | (P.status == ST_SERF)))
        k = int(np.rint(p.s_enc * c.size))
        if k == 0:
            continue
        take = c[np.argsort(P.cell[c])][:k]
        out.extend(take.tolist())
    out = np.array(out, dtype=np.int64)
    holders = np.unique(P.holder[out][P.holder[out] >= 0])
    P.enclosed[out] = True
    P.holder[out] = NO_HOLDER
    P.status[out] = ST_DEMESNE
    P.dues_ua[out] = 0.0
    P.dues_lab[out] = 0.0
    m.dispossessed = holders
    m.events.append((m.year, "enclosure", int(out.size)))
    return out


def _lease_expiry(m):
    P = m.P
    lease = (P.status == ST_LEASE_COMP) | (P.status == ST_LEASE_NEG)
    P.lease_left[lease] -= 1.0
    exp = np.flatnonzero(lease & (P.lease_left <= 0))
    if exp.size:
        P.holder[exp] = NO_HOLDER
        P.status[exp] = ST_VACANT
        P.rent[exp] = 0.0
    return exp


def _lease_out_demesne(m):
    """L-lease is decided in _lord_options; this returns the plots chosen this year."""
    out = getattr(m, "lease_out_now", np.zeros(0, dtype=np.int64))
    m.lease_out_now = np.zeros(0, dtype=np.int64)
    return out


def _update_chi_l(m):
    """χ_l: the share of a lord's income from extra-economic claims (dues and services) (§1.4)."""
    Lr = m.Lr
    serv = Lr.service_days * m.wage
    hired_out = Lr.harvest * np.where(Lr.hired_days + Lr.service_days > 0,
                                      Lr.hired_days / np.maximum(Lr.hired_days + Lr.service_days, EPS), 0.0)
    extra = Lr.dues_in + serv
    econ = Lr.rent_in + hired_out
    Lr.chi[:] = np.where(extra + econ > 0, extra / np.maximum(extra + econ, EPS), 1.0)
    Lr.income[:] = extra + econ + (Lr.harvest - hired_out)
    Lr.income_extra[:] = extra


def _political_accumulation(m):
    """P_l = p0 · income · (mean rival F / own F)^p1, spent (consumed) each year (§1.4)."""
    Lr, p = m.Lr, m.p
    rel = np.where(Lr.F > 0, Lr.F.mean() / np.maximum(Lr.F, EPS), 1.0)
    spend = np.minimum(np.maximum(Lr.grain - Lr.outlay, 0.0), p.p0 * np.maximum(Lr.income, 0.0) * rel ** p.p1)
    Lr.outlay += spend                       # audit-fixes (#8): retinues and followers are paid


def _lord_options(m):
    """One option per lord per year: the best affordable by annualised net yield (§1.4)."""
    H, P, p = m.H, m.P, m.p
    I = _inst()
    nl = m.n_lords
    Lr = m.Lr
    nominal = max(m.pg * m.P_level, EPS)
    rho = p.rho_l
    pe = p_enf(m)
    tenant_mask = (P.holder >= 0) & ((P.status == ST_SERF) | (P.status == ST_CUSTOMARY))
    tenants = np.bincount(P.estate, tenant_mask, nl)
    ua = np.bincount(P.estate, P.dues_ua * tenant_mask, nl) / nominal
    live = np.flatnonzero(H.alive[: H.n])
    ok_share = np.bincount(H.lord[live], H.arrears[live] <= 0, nl) / np.maximum(np.bincount(H.lord[live], minlength=nl), 1)
    # L-levy
    # audit-fixes (#4): a levy only pays on tenants who would not do better elsewhere after it; on the rest
    # the lord gains nothing (they leave or withhold), so dues are capped by the land market
    alt = alt_rent_acre(m)
    after = P.dues_ua * (1.0 + p.dues_step) / nominal
    stay = tenant_mask & (after <= alt * P.area)
    stay_share = np.bincount(P.estate, stay, nl) / np.maximum(tenants, 1)
    levy = p.dues_step * ua * ok_share * stay_share * (1.0 - m.S_v * (1.0 - pe))
    if m.cfg.demand_extraction:
        # D-21: a levy is only worth making to meet a need the lord's other income does not cover
        _, dues_now, _ = _lord_income_parts(m)
        levy = np.where(getattr(Lr, "dues_need", np.full(nl, np.inf)) > dues_now, levy, -np.inf)
    # L-col: a block of frontier plots settled on customary tenure
    front = np.flatnonzero(P.use == USE_WASTE)
    k = int(p.col_block)
    acres_block = float(P.area[front[:k]].sum()) if front.size else 0.0
    col = np.full(nl, -np.inf)
    # audit-fixes (#6): new land is worth the current going rent or due, and only if someone wants land: while
    # settled land stands vacant, a newly cleared block would find no tenant
    vacant_now = np.any((P.status == ST_VACANT) & (P.use != USE_WASTE))
    if front.size >= 1 and not vacant_now:
        dues_new = alt * acres_block
        col[:] = dues_new - rho * p.col_cost * acres_block
    # L-buy: plots vacant this year whose expected rent exceeds dues
    vac = np.flatnonzero((P.status == ST_VACANT) & (P.use != USE_WASTE))
    rent_acre = m.last_rent_acre
    buy = np.full(nl, -np.inf)
    if vac.size and m.arm_now in LEASING_ARMS:
        exp_r = (rent_acre * P.area[vac]) if rent_acre > 0 else p.phi * LS.expected_plot_crop(m, vac)
        gain = exp_r - P.custom_ua[vac] / nominal
        best = np.full(nl, -np.inf)
        np.maximum.at(best, P.estate[vac], gain)
        buy = best
    # L-coerce
    dF = p.coerce_step * Lr.F
    pe_new = (Lr.F + dF * p.levy_eff) / (Lr.F + dF * p.levy_eff + p.r0 * m.S_v + EPS)
    coerce = (pe_new - pe) * m.S_v * ua * p.dues_step + 0.0 - p.c_e * tenants * Q * p.coerce_step
    # L-improve: only where demesne is worked mainly by hired labour
    tot = Lr.hired_days + Lr.service_days
    hired_share = np.where(tot > 0, Lr.hired_days / np.maximum(tot, EPS), 0.0)
    dem_ara = np.bincount(P.estate, P.area * (P.status == ST_DEMESNE) * (P.use == USE_ARABLE), nl)
    meanN = np.bincount(P.estate, P.N * (P.status == ST_DEMESNE), nl) / np.maximum(np.bincount(P.estate, P.status == ST_DEMESNE, nl), 1)
    dYdN = p.Y_max_q2 * p.K_N / (meanN + p.K_N) ** 2
    improve = np.where(hired_share > 0.5,
                       p.improve_N * dYdN * dem_ara * (1.0 - p.fallow_share) * I.annuity(m, p.H_her) * rho
                       - rho * p.improve_cost_share * p.col_cost * dem_ara, -np.inf)
    # L-lease: demesne in hand whose expected rent beats in-hand net yield
    lease = np.full(nl, -np.inf)
    if m.arm_now in LEASING_ARMS:
        dem = np.flatnonzero((P.status == ST_DEMESNE) & (P.holder == NO_HOLDER) & (P.use != USE_WASTE))
        if dem.size:
            exp_r = (rent_acre * P.area[dem]) if rent_acre > 0 else p.phi * LS.expected_plot_crop(m, dem)
            inhand = LS.expected_plot_crop(m, dem) - LS.plot_labour(m, dem) * m.wage * hired_share[P.estate[dem]]
            gain = exp_r - inhand
            if m.cfg.demand_extraction and hasattr(Lr, "demand_c"):
                # D-21: a lord whose income already exceeds its demand does not need the demesne's extra profit;
                # it lets demesne whose rent covers in-hand net less the lord's surplus share (running a demesne
                # through bailiffs and hired hands is only worth it while the income is needed)
                other, dues_now, _ = _lord_income_parts(m)
                from .market import lord_reserve
                need_tot = Lr.demand_c + np.maximum(lord_reserve(m) - Lr.grain, 0.0)
                inc = other + dues_now
                slack = np.clip((inc - need_tot) / np.maximum(inc, EPS), 0.0, 1.0)
                gain = gain + slack[P.estate[dem]] * np.maximum(inhand, 0.0)
            g = np.full(nl, -np.inf)
            np.maximum.at(g, P.estate[dem], gain)
            lease = g
            m._lease_gain = (dem, gain)
    opts = np.vstack([levy, col, buy, coerce, improve, lease])
    best = opts.argmax(axis=0)
    val = opts.max(axis=0)
    budget = Lr.grain - p.basket_grain * p.lord_maint - Lr.outlay
    m.lease_out_now = np.zeros(0, dtype=np.int64)
    chosen_lease = []
    for e in range(nl):
        if not np.isfinite(val[e]) or val[e] <= 0:
            continue
        b = best[e]
        if b == O_LEVY:
            sel = tenant_mask & (P.estate == e)
            P.dues_ua[sel] *= 1.0 + p.dues_step
            Lr.levied[e] = True
        elif b == O_COL and budget[e] >= p.col_cost * acres_block:
            fr = np.flatnonzero(P.use == USE_WASTE)[:k]
            Lr.outlay[e] += p.col_cost * acres_block
            P.use[fr] = USE_ARABLE
            P.status[fr] = ST_VACANT
            P.estate[fr] = e
            P.N[fr] = m.N_eq[0]
            P.custom_ua[fr] = alt * P.area[fr] * nominal
            P.dues_ua[fr] = P.custom_ua[fr]
            m.counters["colonised"] += int(fr.size)
        elif b == O_BUY:
            cand = vac[(P.estate[vac] == e)]
            if cand.size:
                pl = cand[0]
                price = P.custom_ua[pl] / nominal / max(rho, EPS)
                if budget[e] >= price:
                    Lr.outlay[e] += price
                    P.status[pl] = ST_DEMESNE
        elif b == O_COERCE and budget[e] >= p.c_e * tenants[e] * Q * p.coerce_step:
            Lr.F[e] += dF[e] * p.levy_eff
            cost = p.c_e * tenants[e] * Q * p.coerce_step
            Lr.outlay[e] += cost
        elif b == O_IMPROVE:
            sel = (P.estate == e) & (P.status == ST_DEMESNE) & (P.use == USE_ARABLE)
            cost = p.improve_cost_share * p.col_cost * float(P.area[sel].sum())
            if budget[e] >= cost:
                P.N[sel] += p.improve_N
                Lr.outlay[e] += cost
        elif b == O_LEASE:
            dem, gain = m._lease_gain
            mine = dem[(P.estate[dem] == e) & (gain > 0)]
            chosen_lease.extend(mine.tolist())      # audit-fixes (#12): every plot whose lease beats keeping it
    m.lease_out_now = np.array(chosen_lease, dtype=np.int64)
    m.lord_choice = best
