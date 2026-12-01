"""Competitive leases: second-price auctions, negotiated fallback, sales of free holdings (spec v1.2 §1.9).

Bidders are households drawn competitive this year with grain for a year's seed. A bid is φ × the bidder's
expected net product of the plot: expected crop less seed, less hired labour beyond the household's spare days
at the expected wage. The winner pays the second-highest bid. At most w_max plots are won per household per
year; with fewer than min_bidders bidders the plot goes on a negotiated lease at historic dues.
"""
from __future__ import annotations

import numpy as np

from .register import CONST
from ._jit import njit
from .state import (NO_HOLDER, USE_ARABLE, USE_WASTE, ST_FREE, ST_DEMESNE, ST_LEASE_NEG, ST_LEASE_COMP,
                    ST_VACANT, ST_CUSTOMARY, FIX_FIXED, RULE_COMP)

EPS = CONST["eps"]


def expected_plot_crop(m, plots):
    """Expected annual net crop (bu) of a plot: expected yield on its cropped share less seed."""
    p, P = m.p, m.P
    ymax = np.array([p.Y_max_q1, p.Y_max_q2, p.Y_max_q3])[P.quality[plots]]
    crop_share = np.where(P.use[plots] == USE_ARABLE, 1.0 - p.fallow_share, 0.0)
    y = ymax * m.ysat(P.N[plots]) * p.peasant_yield_ratio * crop_share * P.area[plots]
    seed = p.seed_per_acre * crop_share * P.area[plots]
    # pasture plots: valued by the sheep they carry (wool sold as cloth input) at the cloth price
    wool_v = np.where(P.use[plots] == USE_ARABLE, 0.0,
                      P.area[plots] * (p.sheep_per_acre * p.wool_per_sheep / p.wool_per_cloth * m.pc / m.pg
                                       + p.dairy_bu_acre))                       # D-17: and dairy
    return np.maximum(y - seed, 0.0) + wool_v


def plot_labour(m, plots):
    """Days a plot needs a year: cultivation for arable, herding for pasture (D-10)."""
    p, P = m.p, m.P
    crop_share = np.where(P.use[plots] == USE_ARABLE, 1.0 - p.fallow_share, 0.0)
    herd = np.where(P.use[plots] == USE_ARABLE, 0.0, p.sheep_per_acre * p.herd_days_sheep + p.dairy_days_acre)
    return (p.total_days_acre * crop_share + herd) * P.area[plots]


def bidder_pool(m):
    H, p = m.H, m.p
    live = np.flatnonzero(H.alive[: H.n])
    comp = H.rule[live] == RULE_COMP
    if m.cfg.refill_bid:   # refill-fix: couples formed this year bid for land too
        pend = getattr(m, "pending_niche", np.zeros(0, dtype=np.int64))
        comp = comp | np.isin(live, pend)
    pool = live[comp & (H.grain[live] > 0)]
    cap_year = m._workers(pool) * (p.days_per_subwindow * CONST["subwindows"] * len((0, 1, 2)) + p.days_slack_quarter)
    used = m.own_days[pool] if m.own_days.size >= H.n else np.zeros(pool.size)
    spare = np.maximum(cap_year - used, 0.0)
    return pool, spare


def own_labour_cost(m, lab, spare):
    """audit-fixes (#3): the cost of working a plot. Days beyond the household's spare days are hired at the
    wage; its own days are costed at their opportunity cost, the wage times the chance of finding work (last
    year's peak employment rate)."""
    hired = np.maximum(lab - spare, 0.0)
    own = np.minimum(lab, spare)
    return hired * m.wage + own * m.wage * getattr(m, "emp_rate", 0.0)


def plot_value(m, plots, spare=0.0):
    """What a plot is worth to a holder for a year: expected net crop less the cost of working it."""
    return expected_plot_crop(m, plots) - own_labour_cost(m, plot_labour(m, plots), spare)


@njit
def _resolve(bids, who, wmax, minb, random_winner, u, nmax):
    """Sequential second-price resolution with a cap of wmax[h] wins per bidder h. who: bidder ids (−1 = none)."""
    n, k = bids.shape
    win = np.full(n, -1, np.int64)
    rent = np.zeros(n)
    nb = np.zeros(n, np.int64)
    wins = np.zeros(nmax, np.int64)
    for j in range(n):
        best, second, bi, cnt = -1.0, -1.0, -1, 0
        cand = np.full(k, -1, np.int64)
        for c in range(k):
            h = who[j, c]
            if h < 0 or bids[j, c] <= 0.0:
                continue
            if wins[h] >= wmax[h]:
                continue
            cand[cnt] = c
            cnt += 1
            b = bids[j, c]
            if b > best:
                second = best
                best = b
                bi = c
            elif b > second:
                second = b
        nb[j] = cnt
        if cnt < minb:
            continue
        if random_winner:
            bi = cand[int(u[j] * cnt) % cnt]
        h = who[j, bi]
        win[j] = h
        rent[j] = second
        wins[h] += 1
    return win, rent, nb


def auction(m, offered, kind):
    """Auction the offered plots (vectorised bids, sequential resolution). Returns the unsold plots."""
    if offered.size == 0:
        return offered
    H, P, p, rng = m.H, m.P, m.p, m.rng["allocation"]
    pool, spare = bidder_pool(m)
    order = rng.permutation(offered)
    if pool.size == 0:
        return order
    K = min(int(p.K_bid), pool.size)
    # K distinct random bidders per plot (argpartition: linear time, same distribution as a full shuffle)
    idx = np.argpartition(rng.random((order.size, pool.size)), K - 1, axis=1)[:, :K] \
        if pool.size <= K * CONST["per_100"] and K < pool.size else \
        (np.argsort(rng.random((order.size, pool.size)), axis=1)[:, :K] if pool.size <= K
         else rng.integers(0, pool.size, (order.size, K)))
    who = pool[idx]
    # postplague-basics: a bidder bids on at most w_max plots (as many as it may win), so the number of bidders
    # per plot falls when plots are plentiful relative to bidders; unbid plots go to negotiation or stay vacant.
    # audit-fixes (#3): a bidder may win as many plots as its spare labour can work (at least w_max), not a fixed
    # count, so holdings can grow when land is plentiful; it bids on that many plots.
    mean_lab = max(float(plot_labour(m, order).mean()), EPS)
    caps = np.maximum(p.w_max, np.floor(spare / mean_lab))
    wcap = np.zeros(H.cap, np.int64)
    wcap[pool] = caps.astype(np.int64)
    per_plot = rng.binomial(pool.size, min(1.0, float(caps.mean()) / order.size), order.size)
    who = np.where(np.arange(K)[None, :] < np.minimum(per_plot, K)[:, None], who, -1)
    sp = spare[idx]
    crop = expected_plot_crop(m, order)[:, None]
    lab = plot_labour(m, order)[:, None]
    seed_ok = (who >= 0) & (H.grain[np.maximum(who, 0)] >= (p.seed_per_acre * P.area[order])[:, None])
    bids = np.where(seed_ok, p.phi * np.maximum(crop - own_labour_cost(m, lab, sp), 0.0), 0.0)
    who = np.where(seed_ok, who, -1)
    win, rent, nb = _resolve(bids, who, wcap, int(p.min_bidders), m.cfg.null == "N2",
                             rng.random(order.size), H.cap)
    sold = win >= 0
    for pl, h, r in zip(order[sold], win[sold], rent[sold]):
        _let(m, pl, h, ST_LEASE_COMP, r)
    if sold.any():
        ra = rent[sold] / np.maximum(P.area[order[sold]], EPS)
        m.last_rent_acre = float(ra.mean())
        m.bid_stats.extend(zip(nb[sold].tolist(), ra.tolist()))
    return order[~sold]


def _let(m, pl, hh, status, rent):
    H, P, p, rng = m.H, m.P, m.p, m.rng["allocation"]
    old = P.holder[pl]
    P.holder[pl] = hh
    P.status[pl] = status
    P.rent[pl] = rent
    mean = m._corner("lease_mean") if m.lords_on else p.lease_mean_en
    P.lease_left[pl] = max(1.0, float(np.rint(mean * rng.uniform(0.5, 1.0 + 0.5))))
    P.dues_ua[pl] = 0.0
    P.dues_lab[pl] = 0.0
    P.fixity[pl] = FIX_FIXED
    if m.held_area.size > hh and m.held_area[hh] <= 0:
        H.home[hh] = P.cell[pl]
        H.lord[hh] = P.estate[pl]


def surrender(m):
    """audit-fixes (#2): a leaseholder gives up a lease whose rent exceeds what the plot is now worth to it
    (expected net crop less the cost of working it). Without this, rents fixed for ~25 years could not follow a
    collapse in land values; the plot returns to the lord to be re-let at the going rate."""
    P, H = m.P, m.H
    lease = np.flatnonzero(((P.status == ST_LEASE_COMP) | (P.status == ST_LEASE_NEG)) & (P.holder >= 0))
    if lease.size == 0:
        return lease
    val = plot_value(m, lease, np.inf)      # the tenant works it itself
    out = lease[P.rent[lease] > val]
    if out.size:
        P.holder[out] = NO_HOLDER
        P.status[out] = ST_VACANT
        P.rent[out] = 0.0
        P.lease_left[out] = 0.0
        m.counters["surrenders"] = m.counters.get("surrenders", 0) + int(out.size)
    return out


def negotiated(m, plots):
    """Plots with fewer than min_bidders bidders: a negotiated lease at historic dues (grain-equivalent of the
    customary UA dues for the plot) to a pending niche household, else a landless household."""
    if plots.size == 0:
        return plots
    H, P, p, rng = m.H, m.P, m.p, m.rng["allocation"]
    live = np.flatnonzero(H.alive[: H.n])
    pend = getattr(m, "pending_niche", np.zeros(0, dtype=np.int64))
    pend = pend[H.alive[pend]] if pend.size else pend
    landless = live[m.held_area[live] <= 0] if m.held_area.size >= H.n else live[:0]
    queue = np.concatenate([pend, rng.permutation(np.setdiff1d(landless, pend))])
    # postplague-basics: when no niche or landless household is left, a holder who wants more land takes the plot
    # at historic dues rather than the lord leaving it empty (a single bidder pays the reserve, not nothing)
    pool, _ = bidder_pool(m)
    n_new = queue.size
    queue = np.concatenate([queue, rng.permutation(np.setdiff1d(pool, queue))]).astype(np.int64)
    left = []
    qi = 0
    m.niches_last = 0.0      # acres let to new or landless households this year
    for pl in plots:
        if P.status[pl] == ST_DEMESNE:
            left.append(pl)
            continue
        if qi >= queue.size:
            left.append(pl)
            continue
        hist = P.custom_ua[pl] / max(m.pg * m.P_level, EPS)
        # audit-fixes (#3): no one takes land at more than it is worth: the negotiated rent is the historic due,
        # but no more than the going market rent or the plot's value to its holder (floor 0)
        mkt_r = m.last_rent_acre * P.area[pl] if getattr(m, "last_rent_acre", 0.0) > 0 else np.inf
        val = max(float(p.phi * plot_value(m, np.array([pl]), np.inf)[0]), 0.0)
        hist = min(hist, mkt_r, val)
        _let(m, pl, queue[qi], ST_LEASE_NEG, hist)
        if qi < n_new:      # fertility-niches: only land going to a new or landless household opens a niche
            m.niches_last += float(P.area[pl])
        qi += 1
    return np.array(left, dtype=np.int64)


def distress_sales(m):
    """Arms with leasing: a free holder hungry for hunger_sell_years sells one plot to the highest competitive
    bidder; the buyer pays the capitalised second bid (at ρ_sale = δ_h), capped by the buyer's grain."""
    H, P, p, rng = m.H, m.P, m.p, m.rng["allocation"]
    live = np.flatnonzero(H.alive[: H.n])
    sellers = live[(H.hungry_years[live] >= p.hunger_sell_years) & (m.held_area[live] > 0)]
    if sellers.size == 0:
        return
    pool, spare = bidder_pool(m)
    if pool.size < p.min_bidders:
        return
    for s in sellers:
        pl = np.flatnonzero((P.holder == s) & (P.status == ST_FREE))
        if pl.size < 2:
            continue
        pl = pl[-1]
        k = rng.choice(pool.size, min(int(p.K_bid), pool.size), replace=False)
        b, sp = pool[k], spare[k]
        keep = b != s
        b, sp = b[keep], sp[keep]
        if b.size < p.min_bidders:
            continue
        # audit-fixes (#10): each bidder values the plot at what it is worth to it (net crop less the cost of
        # working it with its own spare labour) capitalised at δ_h; the highest valuation buys at the second,
        # capped by what the buyer holds. The price therefore falls when land is plentiful or labour dear.
        crop = expected_plot_crop(m, np.array([pl]))[0]
        lab = plot_labour(m, np.array([pl]))[0]
        val = np.maximum(p.phi * (crop - own_labour_cost(m, lab, sp)), 0.0) / max(p.delta_h, EPS)
        o = np.argsort(-val)
        if val[o[0]] <= 0:
            continue
        buyer = b[o[0]]
        price = min(float(val[o[1]]), float(max(H.grain[buyer], 0.0)))
        H.grain[buyer] -= price
        H.grain[s] += price
        P.holder[pl] = buyer
        P.bought[pl] = True
        H.hungry_years[s] = 0
        m.counters["sales"] = m.counters.get("sales", 0) + 1
