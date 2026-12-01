"""Institutions for TERRA v2 Stage 1a: demographic regimes, tenure, κ, lords, leases, resistance, enclosure.

Spec v1.2 §1.3-§1.11. Functions take the model ``m`` and act on its arrays.
"""
from __future__ import annotations

import numpy as np

from . import candidates as CA

from .register import CONST
from . import credit
from .state import (NO_HOLDER, USE_ARABLE, USE_PASTURE, USE_WASTE, ST_SERF, ST_CUSTOMARY, ST_FREE, ST_DEMESNE,
                    ST_LEASE_NEG, ST_LEASE_COMP, ST_VACANT, FIX_FIXED, FIX_ARBITRARY, RULE_SUB, RULE_COERCED,
                    RULE_COMP, CAT_LANDLESS, POP_CATEGORIES)

A2H = CONST["acres_per_ha"]
EPS = CONST["eps"]


# =================================================================================================
# helpers
# =================================================================================================
def ymax_of(m):
    p = m.p
    return np.array([p.Y_max_q1, p.Y_max_q2, p.Y_max_q3])[m.P.quality]


def h_star(m):
    """Subsistence holding: farmland acres that cover a family basket at the region's mean quality now."""
    p, P = m.p, m.P
    ara = P.use == USE_ARABLE
    y = float((ymax_of(m) * m.ysat(P.N) * p.peasant_yield_ratio)[ara].mean()) if ara.any() else 0.0
    net_acre = max((y - p.seed_per_acre) * (1.0 - p.fallow_real) * p.arable_share, EPS)
    family = (2 + p.child_ae * p.init_children) * p.basket_grain
    return family / net_acre


def annuity(m, H):
    """Σ_{t<H} (ρ_N/(1+δ_h))^t: present value of a persistent unit of soil N over horizon H."""
    p = m.p
    r = (1.0 - p.leach - p.erosion) / (1.0 + p.delta_h)
    H = np.maximum(H, 0.0)
    return (1.0 - r ** H) / max(1.0 - r, EPS)


def plot_horizon(m):
    """Fertility horizon H by plot tenure (§1.7 table), shortened under hunger."""
    p, P, H = m.p, m.P, m.H
    st = P.status
    Hh = np.full(P.n, p.H_her)
    Hh = np.where(P.fixity == FIX_ARBITRARY, p.H_her * p.h_arb, Hh)
    Hh = np.where((st == ST_LEASE_COMP) | (st == ST_LEASE_NEG), P.lease_left, Hh)
    exs = getattr(m, "exaction_share", None)
    if exs is not None:
        hi = np.where(P.holder >= 0, P.holder, 0)
        Hh = np.where(st == ST_SERF, p.H_her * (1.0 - exs[hi]), Hh)
    hold = P.holder >= 0
    hi = np.where(hold, P.holder, 0)
    hungry = hold & (H.cover[hi] < p.theta_h)
    return np.where(hungry, Hh * p.h_s, Hh)


def manure_decision(m):
    """B6h: 1 where a household applies its manure (the discounted yield gain over its horizon beats the carting
    cost), else 0. No side effects (D-25 (4) uses it to start the soil at the manuring actually done)."""
    p, P, H = m.p, m.P, m.H
    n = H.cap
    Hp = plot_horizon(m)
    hold = P.holder >= 0
    hi = np.where(hold, P.holder, 0)
    ara = P.use == USE_ARABLE
    K = p.K_N
    dYdN = ymax_of(m) * K / (P.N + K) ** 2 * p.peasant_yield_ratio
    ann = annuity(m, Hp)
    w_shadow = m.pc / m.pg / p.second_good_labour
    manN = H.oxen * p.manure_N_ox + H.sheep * p.manure_N_sheep
    per_ha = np.where(m.A_ara > 0, manN / np.maximum(m.A_ara / A2H, EPS), 0.0)
    gain_plot = np.where(hold & ara, per_ha[hi] * dYdN * P.area * (1.0 - p.fallow_real) * ann, 0.0)
    benefit = np.bincount(hi, gain_plot, n)
    cost = p.c_m * (H.oxen * p.manure_t_ox + H.sheep * p.manure_t_sheep) * w_shadow
    return (benefit >= cost).astype(float)


def manure_effort(m):
    """B6h: apply manure when the discounted yield gain over H beats the carting cost; also set the
    soil-mining flags (crop a fallow plot when hungry and the future loss is worth less than the crop)."""
    p, P, H = m.p, m.P, m.H
    n = H.cap
    Hp = plot_horizon(m)
    hold = P.holder >= 0
    hi = np.where(hold, P.holder, 0)
    ara = P.use == USE_ARABLE
    K = p.K_N
    dYdN = ymax_of(m) * K / (P.N + K) ** 2 * p.peasant_yield_ratio      # bu/acre per kg N/ha
    ann = annuity(m, Hp)
    w_shadow = m.pc / m.pg / p.second_good_labour
    manN = H.oxen * p.manure_N_ox + H.sheep * p.manure_N_sheep
    per_ha = np.where(m.A_ara > 0, manN / np.maximum(m.A_ara / A2H, EPS), 0.0)
    gain_plot = np.where(hold & ara, per_ha[hi] * dYdN * P.area * (1.0 - p.fallow_real) * ann, 0.0)
    benefit = np.bincount(hi, gain_plot, n)
    cost = p.c_m * (H.oxen * p.manure_t_ox + H.sheep * p.manure_t_sheep) * w_shadow
    effort = (benefit >= cost).astype(float)
    m.manure_on = effort
    # mining: hungry holders crop fallow when the crop now beats the discounted loss of fallow N
    fal = (m.rot == 0) & hold
    y_now = ymax_of(m) * m.ysat(P.N) * p.peasant_yield_ratio
    gain_now = (y_now - p.seed_per_acre) * P.area
    loss_pv = p.a_f * dYdN * P.area * ann
    hungry = H.cover[hi] < p.theta_h
    m.mine = fal & hungry & (gain_now > loss_pv)
    return effort


def market_allocated_area(m):
    P = m.P
    farm = P.use != USE_WASTE
    comp = (P.status == ST_LEASE_COMP) | ((P.status == ST_FREE) & P.bought)
    a = float((P.area * (comp & farm)).sum())
    if m.lords_on:
        tot = m.Lr.hired_days + m.Lr.service_days
        hired_share = np.where(tot > 0, m.Lr.hired_days / np.maximum(tot, EPS), 0.0)
        dem = (P.status == ST_DEMESNE) & farm & (hired_share[P.estate] > 0.5)
        a += float((P.area * dem).sum())
    return a


def non_dispossessed(m):
    """Market-allocated share and wage share on the non-dispossessed subset (arms d, ad; spec §4)."""
    P, H = m.P, m.H
    if not P.enclosed.any():
        return np.nan, np.nan
    farm = (P.use != USE_WASTE) & ~P.enclosed
    comp = ((P.status == ST_LEASE_COMP) | ((P.status == ST_FREE) & P.bought)) & farm
    share = float((P.area * comp).sum() / max((P.area * farm).sum(), EPS))
    live = np.flatnonzero(H.alive[: H.n])
    disp = getattr(m, "dispossessed", np.zeros(0, dtype=np.int64))
    keep = live[~np.isin(live, disp)]
    days = m.own_days[keep].sum() + m.hired_in[keep].sum()
    wage = float(m.hired_in[keep].sum() / max(days, EPS))
    return share, wage


def dues_share(m):
    if not m.lords_on:
        return 0.0
    out = float(m.harvest.sum())
    return float(m.H.dues_paid[: m.H.n].sum()) / max(out, EPS)


def claims_residual(m):
    r = credit.residual(m)
    if not m.lords_on:
        return r
    from .lords import claims_residual as cr
    return max(cr(m), r)


# =================================================================================================
# demography: formation and succession (§1.3)
# =================================================================================================
def _wage_opportunity(m):
    p = m.p
    H = m.H
    live = np.flatnonzero(H.alive[: H.n])
    days = m.hired_out[live]
    workers = m._workers(live)
    sup_workers = workers[days > 0].sum()
    if sup_workers <= 0:
        return 0.0
    earn_per_worker = float(days.sum() * m.wage) / sup_workers
    family = (2 + p.child_ae * p.init_children) * p.basket_grain
    # audit-fixes (#5): uncapped; the readiness hazard bounds how fast anyone marries (see formation)
    return float(2 * earn_per_worker / family)


def marr_age_now(m):
    """audit-fixes (#7): the current emergent peasant marriage age (last year's niche couples), for couples
    formed outside the formation hazards (heirs, partible splits, migrants); Levine's 26 before any is seen."""
    return float(getattr(m, "marr_age_run", m.p.marr_age_peasant))


def _subdividers(m, alive):
    """Holders who could give one plot to a marrying child and keep at least h*_min × h* themselves."""
    P, H, p = m.P, m.H, m.p
    hold = P.holder >= 0
    hi = np.where(hold, P.holder, 0)
    nplots = np.bincount(hi, hold, H.cap)
    area = m.held_area
    mean_plot = float(P.area[hold].mean()) if hold.any() else 0.0
    ok = (nplots[alive] >= 2) & (area[alive] - mean_plot >= p.h_star_min * h_star(m))
    return ok


def _partible(m):
    return m._corner("partible") if m.lords_on else m.p.partible_en


def _niche_supply(m, alive, h_ready):
    """Niches opening to marrying couples this year, as a flow of couples (fertility-niches):
    * holdings coming free: last year's grants to new couples where vacancies are let (leasing arms), else the
      vacant plots to be re-granted this year;
    * subdivision: a holder able to spare a plot (keeps ≥ h*_min × h*) and willing (partible custom) gives at
      most one plot a year, and only to a child ready to marry this year, so its contribution is
      partible × min(1, its candidates × h_ready).
    (Before fertility-niches every subdivider counted as a niche every year, a stock against a flow, so
    availability was always ≥ 1 and land never limited or eased marriage.)"""
    P, H, p = m.P, m.H, m.p
    from .lords import LEASING_ARMS
    # a niche is a holding that can carry a family: count land in units of the minimum niche holding
    unit = max(p.h_star_min * h_star(m), EPS)
    if m.lords_on and m.arm_now in LEASING_ARMS and not m.cfg.refill_bid:
        vac = float(getattr(m, "niches_last", 0.0)) / unit          # acres let to new couples last year
    else:
        v = (P.status == ST_VACANT) & (P.use != USE_WASTE)
        vac = float(P.area[v].sum()) / unit
    sub = _subdividers(m, alive)
    hold = P.holder >= 0
    mean_plot = float(P.area[hold].mean()) if hold.any() else 0.0
    sub_flow = float((np.minimum(1.0, CA.ready(m, alive) * h_ready) * sub).sum()) * _partible(m) \
        * min(1.0, mean_plot / unit)
    return vac + sub_flow


def formation(m, alive):
    """Competing hazards for each candidate: niche channel (holders only), wage channel, celibacy.
    Niche channel (fertility-niches): candidates are ready to marry at hazard h_ready (marriage where land is
    abundant, marr_age_ready); they marry at that rate only as far as niches open, so the hazard is
    h_ready × min(1, niches ÷ ready couples)^eta_n. The mean age at marriage then follows from land: early where
    niches are plentiful, late (and more celibacy, through the competing hazard) where they are scarce.
    marr_age_peasant is no longer an input to this channel; it is a check on the emergent pre-plague age.
    D-23: the wage channel shares the readiness hazard; chosen celibacy is vocation only."""
    H, p, rng = m.H, m.p, m.rng["demography"]
    c = CA.ready(m, alive)   # D-22: only candidates of marriageable age (>= marr_min_age) seek a niche
    # D-23: one readiness hazard for everyone; the channels differ only in the means they need (a niche, or wages
    # enough to keep a family). Levine's ages (marr_age_peasant, marr_age_prolet) are no longer inputs here.
    h_ready = 1.0 / (p.marr_age_ready - p.marr_min_age)   # D-22: readiness counts from the marriageable age
    # anyone, holder's child or labourer's, can take up a niche when one opens
    demand = max(float(c.sum()) * h_ready, EPS)
    avail = min(1.0, _niche_supply(m, alive, h_ready) / demand)
    wopp = _wage_opportunity(m)
    m.wage_opp, m.niche_avail = wopp, avail
    hn = np.full(alive.size, h_ready * avail ** p.eta_n)
    # readiness bounds all marriage: the wage channel only serves ready candidates the niche channel did not
    hw = np.minimum(np.full(alive.size, h_ready * min(1.0, wopp) ** p.eta_w), np.maximum(h_ready - hn, 0.0))
    # D-23: no chosen-celibacy hazard. Vocation is a type fixed on coming of age (model._demography), and scarcity
    # produces celibacy only by keeping candidates waiting until the end of fecundity (candidates.age_one_year).
    hc = np.zeros(alive.size)
    ht = hn + hw + hc
    # D-22: candidates have real ages; each age cell faces the household's hazards, and a couple's marriage age
    # is the partners' actual mean age (no longer 1/hazard, which could exceed a lifetime). No one marries below
    # marr_min_age. A niche (a holding to set up on) needs means built up over the years since the marriageable
    # age (service wages, portions), so among ready candidates the niche hazard rises with years waited:
    # weight (years since marr_min_age + 1), normalised over the region's ready pool so that the number of
    # niche marriages is still set by the niches that open. The wage channel needs no stock and stays flat.
    cg = H.cage[alive]
    W = cg.shape[1]
    a0 = CA.min_col(p)
    gate = (np.arange(W) >= a0).astype(float)
    f = gate.copy()
    if m.cfg.seniority:
        yrs = np.maximum(np.arange(W) - a0 + 1.0, 0.0) * gate
        pool = cg.sum(0) * gate
        mean_w = float((yrs * pool).sum() / pool.sum()) if pool.sum() > 0 else 1.0
        f = yrs / max(mean_w, EPS)
    hn_c = hn[:, None] * f[None, :]
    hw_c = hw[:, None] * gate[None, :]
    hc_c = hc[:, None] * gate[None, :]
    ht_c = hn_c + hw_c + hc_c
    pe_c = 1.0 - np.exp(-ht_c)
    k2 = rng.binomial(cg, pe_c)
    sn = np.where(ht_c > 0, hn_c / np.maximum(ht_c, EPS), 0.0)
    sw = np.where(hw_c + hc_c > 0, hw_c / np.maximum(hw_c + hc_c, EPS), 0.0)
    kn2 = rng.binomial(k2, sn)
    kw2 = rng.binomial(k2 - kn2, sw)
    k, kn, kw = k2.sum(1), kn2.sum(1), kw2.sum(1)
    kc = k - kn - kw
    m.form_stats = (float(kn.sum()), float(kw.sum()), float(kc.sum()))
    m.marr_age_obs = [np.nan, np.nan]
    H.cage[alive] = cg - k2
    H.cands[alive] -= k
    CA.to_celibate(H, alive, k2 - kn2 - kw2)   # D-23: celibates keep their ages
    new_ids = []
    for ks2, prolet in ((kn2, False), (kw2, True)):
        rows, cols = np.nonzero(ks2)
        reps = ks2[rows, cols]
        donors = np.repeat(alive[rows], reps)
        acol = np.repeat(cols, reps)
        if donors.size == 0:
            continue
        perm = rng.permutation(donors.size)
        donors, acol = donors[perm], acol[perm]
        if donors.size % 2:   # the unpaired candidate stays a candidate, at its age
            H.cage[donors[-1], acol[-1]] += 1
            H.cands[donors[-1]] += 1
            donors, acol = donors[:-1], acol[:-1]
        pairs = donors.size // 2
        if pairs == 0:
            continue
        parents = donors[::2]
        cats = H.cat[donors]
        for c_from, cnt in zip(*np.unique(cats, return_counts=True)):
            m.L.population.moves[(POP_CATEGORIES[c_from], POP_CATEGORIES[CAT_LANDLESS])] += cnt
        ids = H.add(pairs)
        H.adults[ids] = 2
        H.formed[ids] = m.year
        age = p.cand_entry_age + 0.5 * (acol[::2] + acol[1::2])
        m.marr_age_obs[int(prolet)] = float(age.mean())
        if not prolet:
            m.marr_age_run = float(age.mean())
        H.fec_until[ids] = m.year + np.maximum(0, np.rint(p.fecund_end_age - age)).astype(np.int64)
        H.prolet[ids] = int(prolet)
        H.home[ids] = H.home[parents]
        H.lord[ids] = H.lord[parents]
        H.cat[ids] = CAT_LANDLESS
        H.cover[ids] = 1.0
        H.rule[ids] = RULE_SUB
        seed_niche = 0.0 if prolet else p.seed_per_acre * h_star(m) * p.arable_share * (1.0 - p.fallow_real)
        # a parent endowing several couples in one year shares its grain between them
        npar = np.bincount(parents, minlength=H.cap)[parents]
        dowry = np.minimum(np.maximum(H.grain[parents], 0.0) * 0.5 / npar,
                           p.basket_grain * 2 * p.reserve_subsistence + seed_niche)
        np.subtract.at(H.grain, parents, dowry)
        H.grain[ids] = dowry
        if not prolet:
            new_ids.append((ids, parents))
    if new_ids:
        m.pending_niche = np.concatenate([a for a, _ in new_ids])
        m.pending_parent = np.concatenate([b for _, b in new_ids])
    else:
        m.pending_niche = np.zeros(0, dtype=np.int64)
        m.pending_parent = np.zeros(0, dtype=np.int64)


def migration(m):
    """Island valve. Out: a hungry landless household emigrates with probability emig_rate (its stocks leave
    with it). In: immigrant couples arrive at immig_rate per vacant settled plot, with a year's basket and
    seed, and join the queue for niches."""
    H, P, p, rng = m.H, m.P, m.p, m.rng["demography"]
    live = np.flatnonzero(H.alive[: H.n])
    mig = m.__dict__.setdefault("migr", {})
    mode = m.cfg.migration_mode
    if mode in ("both", "out") and m.held_area.size >= H.n:
        cand = live[(m.held_area[live] <= 0) & (H.cover[live] < p.theta_h)]
        go = cand[rng.random(cand.size) < p.emig_rate]
        if go.size:
            pers = H.adults[go] + H.children[go] + H.cands[go] + H.celibs[go]
            for c, k in zip(H.cat[go], pers):
                v = mig.setdefault(POP_CATEGORIES[c], [0.0, 0.0])
                v[1] += k
            m.flow["grain_out"] += float(np.maximum(H.grain[go], 0.0).sum())
            m.flow["cloth_out"] += float(H.cloth[go].sum())
            H.grain[go] = 0.0
            H.cloth[go] = 0.0
            H.alive[go] = False
            claims_writeoff(m, go) if m.lords_on else credit.writeoff(m, go)
    vac = int(((P.status == ST_VACANT) & (P.use != USE_WASTE)).sum())
    k = int(rng.poisson(p.immig_rate * vac)) if (vac and mode in ("both", "in")) else 0
    if k:
        ids = H.add(k)
        H.adults[ids] = 2
        H.formed[ids] = m.year
        H.fec_until[ids] = m.year + int(p.fecund_end_age - marr_age_now(m))
        cells = rng.integers(0, m.n_settled, k)
        H.home[ids] = cells
        H.lord[ids] = P.estate[cells]
        H.cat[ids] = CAT_LANDLESS
        H.cover[ids] = 1.0
        H.rule[ids] = RULE_SUB
        endow = p.immig_endow * (p.basket_grain * 2 + p.seed_per_acre * h_star(m) * p.arable_share * (1.0 - p.fallow_real))
        H.grain[ids] = endow
        m.flow["grain_in"] += endow * k
        v = mig.setdefault(POP_CATEGORIES[CAT_LANDLESS], [0.0, 0.0])
        v[0] += 2 * k
        m.pending_niche = np.concatenate([m.pending_niche, ids])
        m.pending_parent = np.concatenate([getattr(m, "pending_parent", np.zeros(0, dtype=np.int64)),
                                           np.full(k, -1, dtype=np.int64)])


_MERGE_STOCKS = ("grain", "cloth", "oxen", "sheep", "wool", "arrears", "owed_ua", "owed_rent", "debt", "credit")


def _merge(m, a, b):
    """Household b's widowed adult marries household a's: b's people, stocks, claims and land join a."""
    H, P = m.H, m.P
    for f in ("children", "cands", "celibs"):
        getattr(H, f)[a] += getattr(H, f)[b]
    CA.merge(H, a, b)
    for f in _MERGE_STOCKS:
        getattr(H, f)[a] += getattr(H, f)[b]
    pers_b = H.adults[b] + H.children[b] + H.cands[b] + H.celibs[b]
    for c_from, c_to, k in zip(H.cat[b], H.cat[a], pers_b):
        m.L.population.moves[(POP_CATEGORIES[c_from], POP_CATEGORIES[c_to])] += k
    H.adults[a] = 2
    H.fec_until[a] = np.maximum(H.fec_until[a], H.fec_until[b])
    mine = np.isin(P.holder, b)
    owner = np.full(H.cap, NO_HOLDER, dtype=np.int64)
    owner[b] = a
    P.holder[mine] = owner[P.holder[mine]]
    for f in ("adults", "children", "cands", "celibs"):
        getattr(H, f)[b] = 0
    for f in _MERGE_STOCKS:
        getattr(H, f)[b] = 0.0
    H.alive[b] = False


def remarriage(m):
    """Widowed adults of fecund age remarry (fertility-niches). A widow already has a household, so no niche is
    needed: they remarry at the readiness hazard. Partners come first from other remarrying widows (the two
    households merge), then from candidates. Before fertility-niches widows could marry only candidates, so a
    plague that broke many marriages left hundreds of single-adult households with no way to pair, a
    fertility sink that turned plague troughs into collapses."""
    H, p, rng = m.H, m.p, m.rng["demography"]
    live = np.flatnonzero(H.alive[: H.n])
    wid = live[(H.adults[live] == 1) & (H.fec_until[live] > m.year)]
    if wid.size == 0:
        return
    h = 1.0 / (p.marr_age_ready - p.marr_min_age)   # D-25 (3): the same readiness hazard as first marriages
    wid = rng.permutation(wid[rng.random(wid.size) < 1.0 - np.exp(-h)])
    npair = wid.size // 2
    if npair:
        _merge(m, wid[:npair], wid[npair: 2 * npair])
    rest = wid[2 * npair:]
    live = np.flatnonzero(H.alive[: H.n])
    pool = live[H.cands[live] > 0]
    k = min(rest.size, int(H.cands[pool].sum())) if pool.size else 0
    if k == 0:
        return
    donors = rng.choice(np.repeat(pool, H.cands[pool]), k, replace=False)
    CA.take_random(H, donors, rng, CA.min_col(p))   # D-22
    wed = rest[:k]
    H.adults[wed] = 2
    for c_from, c_to in zip(H.cat[donors], H.cat[wed]):
        m.L.population.moves[(POP_CATEGORIES[c_from], POP_CATEGORIES[c_to])] += 1


def succession(m):
    """Heads replaced when the couple has died; extinct households release their plots; partible splits."""
    H, P, p, rng = m.H, m.P, m.p, m.rng["demography"]
    live = np.flatnonzero(H.alive[: H.n])
    gone = live[H.adults[live] == 0]
    m.succeeded = np.zeros(0, dtype=np.int64)
    if gone.size == 0:
        return
    ca, ce, ch = H.cands[gone], H.celibs[gone], H.children[gone]
    take_c = np.minimum(2, ca)
    take_e = np.where(take_c == 0, np.minimum(1, ce), 0)
    take_k = np.where((take_c == 0) & (take_e == 0), np.minimum(1, ch), 0)
    H.adults[gone] = take_c + take_e + take_k
    took = CA.take_k(H, gone, take_c, rng, CA.min_col(p))   # D-22: the heirs' actual ages (also lowers cands)
    CA.take_celib(H, gone[take_e > 0], rng)   # D-23
    CA.take_eldest_child(H, gone[take_k > 0])   # D-25 (1): the eldest child heads the household
    H.formed[gone] = m.year
    heir_age = np.array([p.cand_entry_age + t.mean() if t.size == 2 else marr_age_now(m) for t in took])
    H.fec_until[gone] = np.where(take_c == 2, m.year + np.maximum(0, np.rint(p.fecund_end_age - heir_age))
                                 .astype(np.int64), m.year)
    # a single heir marries a candidate from another household when one is available
    single = gone[(H.adults[gone] == 1) & (take_k == 0)]
    if single.size:
        pool = live[H.cands[live] > 0]
        if pool.size:
            k = min(single.size, int(H.cands[pool].sum()))
            donors = rng.choice(np.repeat(pool, H.cands[pool]), k, replace=False)
            sp = CA.age_of(p, CA.take_random(H, donors, rng, CA.min_col(p)))   # D-22: the spouse's actual age
            wed = single[:k]
            H.adults[wed] = 2
            H.fec_until[wed] = m.year + np.maximum(0, np.rint(p.fecund_end_age - sp)).astype(np.int64)
            for c_from, c_to in zip(H.cat[donors], H.cat[wed]):
                m.L.population.moves[(POP_CATEGORIES[c_from], POP_CATEGORIES[c_to])] += 1
    ext = gone[H.adults[gone] == 0]
    if ext.size:
        H.alive[ext] = False
        mine = np.isin(P.holder, ext)
        P.holder[mine] = NO_HOLDER
        P.status[mine] = np.where(P.status[mine] == ST_DEMESNE, ST_DEMESNE, ST_VACANT)
        P.lease_left[mine] = 0.0
        P.rent[mine] = 0.0
        if m.lords_on:
            np.add.at(m.Lr.grain, H.lord[ext], H.grain[ext])
            np.add.at(m.Lr.cloth, H.lord[ext], H.cloth[ext])
            claims_writeoff(m, ext)
        else:
            credit.writeoff(m, ext)
            m.flow["escheat"] += float(H.grain[ext].sum())
            m.flow["cloth_escheat"] = m.flow.get("cloth_escheat", 0.0) + float(H.cloth[ext].sum())
        H.grain[ext] = 0.0
        H.cloth[ext] = 0.0
    heirs = gone[H.adults[gone] > 0]
    m.succeeded = heirs
    # partible inheritance: split half of the plots off to a new household of two candidates
    part = m._corner("partible") if m.lords_on else p.partible_en
    if heirs.size == 0:
        return
    nplots = np.bincount(np.where(P.holder >= 0, P.holder, 0), P.holder >= 0, H.cap)
    can = heirs[(nplots[heirs] >= 2) & (H.cands[heirs] >= 2)]
    split = can[rng.random(can.size) < part]
    if split.size == 0:
        return
    ids = H.add(split.size)
    H.adults[ids] = 2
    sa = np.array([CA.age_of(p, t).mean() for t in CA.take_k(H, split, np.full(split.size, 2), rng, CA.min_col(p))])   # D-22
    H.formed[ids] = m.year
    H.fec_until[ids] = m.year + np.maximum(0, np.rint(p.fecund_end_age - sa)).astype(np.int64)
    H.home[ids], H.lord[ids], H.cat[ids] = H.home[split], H.lord[split], H.cat[split]
    H.cover[ids] = 1.0
    for par, child in zip(split, ids):
        pl = np.flatnonzero(P.holder == par)
        give = pl[: pl.size // 2]
        P.holder[give] = child
        H.home[child] = P.cell[give[0]]
    m.counters["subdivided"] += int(split.size)


def subdivide_for_pending(m):
    """Pending niche households that found no vacant plot receive one plot from their parent, if the parent
    can spare it (keeps ≥ h*_min × h*) and is willing (probability = the partible-inheritance custom)."""
    H, P, rng = m.H, m.P, m.rng["allocation"]
    pend = getattr(m, "pending_niche", np.zeros(0, dtype=np.int64))
    par = getattr(m, "pending_parent", np.zeros(0, dtype=np.int64))
    if pend.size == 0:
        return
    has = m.held_area[pend] > 0 if m.held_area.size >= H.n else np.zeros(pend.size, bool)
    held_now = np.bincount(np.where(P.holder >= 0, P.holder, 0), P.area * (P.holder >= 0), H.cap)
    todo = np.flatnonzero((held_now[pend] <= 0) & (par >= 0) & H.alive[np.maximum(par, 0)])
    if todo.size == 0:
        return
    ok = _subdividers(m, par[todo]) & (rng.random(todo.size) < _partible(m))
    for k in todo[ok]:
        pl = np.flatnonzero(P.holder == par[k])
        if pl.size < 2:
            continue
        give = pl[-1]
        P.holder[give] = pend[k]
        H.home[pend[k]] = P.cell[give]
        H.lord[pend[k]] = P.estate[give]
        m.counters["subdivided"] += 1


def allocate_vacant_customary(m, statuses=None):
    """Arm none / arm (0): vacant plots go to new niche households first, then to landless households,
    on free tenure (no lords) or customary tenure at historic dues (arm 0)."""
    H, P, p, rng = m.H, m.P, m.p, m.rng["allocation"]
    vac = np.flatnonzero((P.status == ST_VACANT) & (P.use != USE_WASTE))
    m.niches_last = 0.0
    if vac.size == 0:
        subdivide_for_pending(m)
        return
    rng.shuffle(vac)
    live = np.flatnonzero(H.alive[: H.n])
    landless = live[m.held_area[live] <= 0] if hasattr(m, "held_area") and m.held_area.size >= H.n else live[:0]
    pend = getattr(m, "pending_niche", np.zeros(0, dtype=np.int64))
    small = live[(m.held_area[live] > 0) & (m.held_area[live] < h_star(m))]
    small = small[np.argsort(m.held_area[small])]
    queue = np.concatenate([pend, rng.permutation(np.setdiff1d(landless, pend)), np.setdiff1d(small, pend)])
    hs = h_star(m) * p.h_star_min
    take = []
    qi, acc = 0, 0.0
    for v in vac:
        if qi >= queue.size:
            break
        take.append((v, queue[qi]))
        acc += P.area[v]
        if acc >= hs:
            qi, acc = qi + 1, 0.0
    if not take:
        return
    pl = np.array([t[0] for t in take])
    hh = np.array([t[1] for t in take])
    P.holder[pl] = hh
    if m.lords_on:
        P.status[pl] = ST_CUSTOMARY
        P.fixity[pl] = FIX_FIXED if m.cfg.corner == "fr" else np.where(
            rng.random(pl.size) < p.arbitrary_share_en, FIX_ARBITRARY, FIX_FIXED)
        P.dues_ua[pl] = P.custom_ua[pl]
    else:
        P.status[pl] = ST_FREE
    H.home[hh] = P.cell[pl]
    H.lord[hh] = P.estate[pl]
    m.niches_last = float(P.area[pl].sum())
    subdivide_for_pending(m)


# =================================================================================================
# κ (§1.7)
# =================================================================================================
def _box_sum(grid, r):
    """Sum over a (2r+1)² box around every cell, by a summed-area table."""
    S = np.pad(grid, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    n0, n1 = grid.shape
    i, j = np.arange(n0), np.arange(n1)
    i0, i1 = np.clip(i - r, 0, n0), np.clip(i + r + 1, 0, n0)
    j0, j1 = np.clip(j - r, 0, n1), np.clip(j + r + 1, 0, n1)
    return S[i1][:, j1] - S[i0][:, j1] - S[i1][:, j0] + S[i0][:, j0]


def local_pc(m):
    P, side = m.P, m.side
    farm = P.use != USE_WASTE
    mk = ((P.status == ST_LEASE_COMP) | ((P.status == ST_FREE) & P.bought)) & farm
    if m.lords_on:
        tot = m.Lr.hired_days + m.Lr.service_days
        hs = np.where(tot > 0, m.Lr.hired_days / np.maximum(tot, EPS), 0.0)
        mk = mk | ((P.status == ST_DEMESNE) & farm & (hs[P.estate] > 0.5))
    g_m = np.zeros(side * side)
    g_a = np.zeros(side * side)
    g_m[P.cell] = P.area * mk
    g_a[P.cell] = P.area * farm
    r = int(m.p.r_pc)
    num = _box_sum(g_m.reshape(side, side), r).ravel()
    den = _box_sum(g_a.reshape(side, side), r).ravel()
    return np.where(den > 0, num / np.maximum(den, EPS), 0.0)


def _sigma_d(m, live):
    """σ: share of last year's basket from non-market access; d: cash share of obligations."""
    H, P, p = m.H, m.P, m.p
    hold = P.holder >= 0
    hi = np.where(hold, P.holder, 0)
    nonmkt = hold & ~((P.status == ST_LEASE_COMP) | ((P.status == ST_FREE) & P.bought))
    y = getattr(m, "plot_yield", np.zeros(P.n))
    own = np.bincount(hi, y * nonmkt, H.cap)[live]
    seed = m.seed_need[live] * np.where(m.A_ara[live] > 0, np.bincount(hi, P.area * nonmkt * (P.use == USE_ARABLE), H.cap)[live] / np.maximum(m.A_ara[live], EPS), 0.0)
    dues = H.dues_paid[live]
    need = p.basket_grain * m._ae(live)
    sigma = np.clip((own - seed - dues) / np.maximum(need, EPS), 0.0, 1.0)
    obl = H.obligations[live]
    cash = H.owed_cash_share[live] if hasattr(H, "owed_cash_share") else np.zeros(live.size)
    d = np.where(obl > 0, cash, 0.0)
    landless = m.held_area[live] <= 0
    sigma = np.where(landless, 0.0, sigma)
    d = np.where(landless, 1.0, d)
    return sigma, d


def init_kappa(m):
    H = m.H
    live = np.flatnonzero(H.alive[: H.n])
    m.mine = np.zeros(m.P.n, dtype=bool)
    m.manure_on = np.ones(H.cap)
    m.niches_last = 0.0
    m.pending_niche = np.zeros(0, dtype=np.int64)
    H.lord[live] = m.P.estate[np.clip(H.home[live], 0, m.P.n - 1)]
    H.cat[live] = H.cat[live]
    m.a0_eff = m.p.a0
    m.pc_cells = np.zeros(m.side * m.side)
    _kappa_core(m, live, first=True)


def _kappa_core(m, live, first=False):
    H, p, rng = m.H, m.p, m.rng["behaviour"]
    cfg = m.cfg
    sigma, d = _sigma_d(m, live) if not first else (np.where(m.held_area[live] > 0, 1.0, 0.0),
                                                     np.where(m.held_area[live] > 0, H.dcash[live], 1.0))
    if cfg.freeze_sigma and hasattr(m, "sigma0"):
        sigma = m.sigma0[np.clip(live, 0, m.sigma0.size - 1)] if m.sigma0.size >= H.n else sigma
    pc_cells = local_pc(m) if not first else np.zeros(m.side * m.side)
    pc = pc_cells[np.clip(H.home[live], 0, pc_cells.size - 1)]
    if cfg.freeze_pc:
        pc = np.zeros_like(pc)
    if cfg.null == "N1":
        perm = rng.permutation(live.size)
        sigma, pc, d = sigma[perm], pc[perm], d[perm]
    if first and cfg.kappa_min:
        lin = p.a1 * (1.0 - sigma) + p.a2 * pc + p.a3 * d
        m.a0_eff = np.log(p.kappa_min_star / (1.0 - p.kappa_min_star)) - float(lin.max(initial=0.0))
    z = m.a0_eff + p.a1 * (1.0 - sigma) + p.a2 * pc + p.a3 * d
    kap = 1.0 / (1.0 + np.exp(-z))
    if cfg.null == "N1b":
        kap = np.full_like(kap, kap.mean() if kap.size else 0.0)
    H.kappa[live], H.sigma[live], H.dcash[live] = kap, sigma, d
    if first:
        m.sigma0 = np.zeros(H.cap)
        m.sigma0[live] = sigma
    comp = rng.random(live.size) < kap
    H.rule[live] = np.where(comp, RULE_COMP, np.where(H.chi[live] > p.chi_star, RULE_COERCED, RULE_SUB))


def update_kappa(m):
    live = np.flatnonzero(m.H.alive[: m.H.n])
    _kappa_core(m, live)


def after_burn_in(m):
    """t = 0 bookkeeping after the burn-in: σ(0) for the mediator test, κ_min override, counters."""
    live = np.flatnonzero(m.H.alive[: m.H.n])
    m.sigma0 = np.zeros(m.H.cap)
    m.sigma0[live] = m.H.sigma[live]
    if m.cfg.kappa_min:
        p = m.p
        lin = p.a1 * (1.0 - m.H.sigma[live]) + p.a2 * 0.0 + p.a3 * m.H.dcash[live]
        m.a0_eff = np.log(p.kappa_min_star / (1.0 - p.kappa_min_star)) - float(lin.max(initial=0.0))


def after_compact(m, remap):
    pn = getattr(m, "pending_niche", None)
    if pn is not None and pn.size:
        r = remap[np.clip(pn, 0, remap.size - 1)]
        m.pending_niche = r[r >= 0]
    pp = getattr(m, "pending_parent", None)
    if pp is not None and pp.size and pn is not None:
        m.pending_parent = np.zeros(0, dtype=np.int64)
        m.pending_niche = np.zeros(0, dtype=np.int64)
    if hasattr(m, "succeeded"):
        r = remap[np.clip(m.succeeded, 0, remap.size - 1)]
        m.succeeded = r[r >= 0]




# =================================================================================================
# lords, dues, tenure, resistance, enclosure (lords.py) and leases (leases.py)
# =================================================================================================
from .lords import (init_lords, settle_obligations, enforcement_quarter, services_due, compliance,  # noqa: E402
                    services_shortfall, annual, claims_writeoff)
