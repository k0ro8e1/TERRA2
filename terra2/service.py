"""Servants in husbandry (D-12, branch `servants-sexes`).

Annual contracts made at Michaelmas. Unmarried young people (candidates) from landless and small households go
into service with landholders who hired day labour last year. For the year a servant:
* works for the host, not the home household (`_workers` moves the servant's days);
* eats at the host's table (`_ae` moves the servant's board);
* is paid a cash wage (in grain) at hiring, which goes to the home household, saved toward marriage;
* cannot marry (formation excludes candidates in service).

Demand by sex follows the work: a host's demand for women servants is the herding and dairy share of its labour
(pasture), and for men the arable share. A host takes a servant when a servant's year of peak and slack work, at
the day wages, is worth more than board plus the servant wage. Supply: any household sends out as many young
people as its own work did not need last year (service as a life-cycle stage, not only for the poor). Men's and women's servant wages each move with excess demand, like a price.
Lords' famuli (demesne servants) are not included.
"""
from __future__ import annotations

import numpy as np

from .register import CONST
from . import market as mkt

EPS = CONST["eps"]


def hire(m, alive):
    H, p, rng = m.H, m.p, m.rng["allocation"]
    H.serv[: H.n] = 0
    H.serv_f[: H.n] = 0
    H.serv_in[: H.n] = 0.0
    if not hasattr(m, "serv_wage"):
        m.serv_wage = np.zeros(2)                  # men, women: grain a year on top of board
    peak_cap = p.days_per_subwindow * CONST["subwindows"] * (CONST["quarters"] - 1)
    value = peak_cap * m.wage + p.days_slack_quarter * mkt.slack_wage(m)
    board = p.basket_grain
    held = m.held_area[alive]
    need = np.where(held > 0, m.hired_in[alive] / peak_cap, 0.0)
    herd = m.A_pas[alive] * (p.sheep_per_acre * p.herd_days_sheep + p.dairy_days_acre)
    ara = m.A_ara[alive] * (1.0 - p.fallow_share) * p.total_days_acre
    f_share = np.where(herd + ara > 0, herd / np.maximum(herd + ara, EPS), 0.0)
    # supply: a household sends out as many young people as its own work does not need (spare days last year,
    # in servant-years), whatever its size; sexes in proportion to its candidates
    year_cap = peak_cap + p.days_slack_quarter
    spare = np.floor(np.maximum(m.avail_days[alive] - m.own_days[alive], 0.0) / year_cap).astype(np.int64)
    n_sup = np.minimum(H.cands[alive], spare)
    sup_f = rng.hypergeometric(H.cands_f[alive], np.maximum(H.cands[alive] - H.cands_f[alive], 0), n_sup)
    stats = []
    for sex, demand_share, supply in ((0, 1.0 - f_share, n_sup - sup_f), (1, f_share, sup_f)):
        W = m.serv_wage[sex]
        afford = H.grain[alive] >= W
        D_h = np.where(afford & (value > board + W), need * demand_share, 0.0)
        S_h = np.maximum(supply, 0)
        D, S = float(D_h.sum()), float(S_h.sum())
        X = min(D, S)
        n_out = rng.binomial(S_h, X / S) if S > 0 and X > 0 else np.zeros(alive.size, np.int64)
        N = float(n_out.sum())
        if N > 0:
            take = D_h * (N / D)
            H.serv_in[alive] += take
            H.serv[alive] += n_out
            if sex == 1:
                H.serv_f[alive] += n_out
            pay = np.minimum(take * W, np.maximum(H.grain[alive], 0.0))
            H.grain[alive] -= pay
            H.grain[alive] += n_out * (pay.sum() / N)
        if m.cfg.market_live:
            m.serv_wage[sex] = max(W + p.lambda_p * (D - S) / max(S, 1.0) * board, 0.0)
        stats.append(N)
    m.serv_stats = stats
