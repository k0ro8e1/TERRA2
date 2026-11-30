"""Grain loans (D-3, branch lord-sales).

Grain held above a holder's reserve has three fates: it is spent, lent, or it spoils. Each quarter, after the
goods session and before consumption, households short of the quarter's basket may borrow it from holders of
grain above their reserve (households: ``market.reserve``; lords: ``market.lord_reserve``).

* Borrowers: households holding land. A lender advances grain only while the borrower's expected net crop
  (expected harvest less seed) covers the debt with interest; the landless have no crop to pledge.
* Matching is pooled and pro rata: each lender's claim is a share of the pool, each borrower owes the pool.
  This keeps total debt equal to total claims without bilateral bookkeeping.
* At Michaelmas debt and claims grow by ``loan_rate`` (risk-free rate grossed up for default); borrowers repay from grain above next year's seed;
  repayment is shared among creditors pro rata to their claims. ``default_rate`` of what is still owed is
  written off, as for arrears. Unpaid debt rolls over.
* Claims of and on households that die out, exit or flee are written off; each write-off is matched on the
  other side pro rata, so the claims ledger stays closed.
"""
from __future__ import annotations

import numpy as np

from .register import CONST

EPS = CONST["eps"]
Q = CONST["quarters"]
Q3 = CONST["Q3"]


def loan_rate(p):
    """Starting interest on grain loans: the lender's risk-free return grossed up for expected default,
    (1 + r) (1 − default_rate) = 1 + risk_free_rate."""
    return (1.0 + p.risk_free_rate) / (1.0 - p.default_rate) - 1.0


def rate(m):
    """audit-fixes (#9): the current loan rate, which clears the loan market (see annual)."""
    if not hasattr(m, "loan_r"):
        m.loan_r = loan_rate(m.p)
    return m.loan_r


def rate_floor(p):
    """A lender can always hold the composite instead, at zero return; so it lends only if, after expected
    default, it gets back at least what it lent."""
    return 1.0 / (1.0 - p.default_rate) - 1.0


def capacity(m, alive):
    """audit-fixes (#9): what a household can repay in a year: expected net crop plus wage earnings, less a
    year's food. The landless pledge their wages."""
    H, p = m.H, m.p
    crop = np.maximum(m.expected_harvest_hh[alive] - m.seed_need[alive], 0.0)
    wages = H.ywage[alive]                   # last year's wage earnings
    return np.maximum(crop + wages - p.basket_grain * m._ae(alive), 0.0)


def _shrink(arr, idx, amount):
    """Reduce arr[idx] by `amount` in total, pro rata to its entries."""
    tot = float(arr[idx].sum())
    if tot <= 0 or amount <= 0:
        return
    arr[idx] *= max(1.0 - amount / tot, 0.0)


def _creditors(m):
    H = m.H
    live = np.flatnonzero(H.alive[: H.n])
    return live, float(H.credit[live].sum()) + float(m.Lr.credit.sum())


def _shrink_claims(m, amount):
    live, tot = _creditors(m)
    if tot <= 0 or amount <= 0:
        return
    f = max(1.0 - amount / tot, 0.0)
    m.H.credit[live] *= f
    m.Lr.credit *= f


def session(m, alive):
    from . import market as mkt
    H, p = m.H, m.p
    need = p.basket_grain * m._ae(alive) / Q
    protect = m.seed_need[alive] if m.quarter == Q3 else 0.0
    short = np.maximum(need - np.maximum(H.grain[alive] - protect, 0.0), 0.0)
    pledge = capacity(m, alive) / (1.0 + rate(m))
    want = np.minimum(short, np.maximum(pledge - H.debt[alive], 0.0))
    give_h = np.maximum(H.grain[alive] - mkt.reserve(m, alive), 0.0)
    give_h = np.where(want > 0, 0.0, give_h)            # no one lends and borrows in the same quarter
    give_l = np.maximum(m.Lr.grain - mkt.lord_reserve(m), 0.0) if m.lords_on else np.zeros_like(m.Lr.grain)
    D, S = want.sum(), give_h.sum() + give_l.sum()
    m.credit_DS[0] += D
    m.credit_DS[1] += S
    X = min(D, S)
    if X <= 0:
        return
    got = want * (X / D)
    gh, gl = give_h * (X / S), give_l * (X / S)
    H.grain[alive] += got - gh
    m.Lr.grain -= gl
    H.debt[alive] += got
    H.credit[alive] += gh
    m.Lr.credit += gl
    m.loans_year += X


def annual(m, alive):
    """Michaelmas: interest, repayment from grain above seed, write-off of the default share."""
    H, p = m.H, m.p
    live, _ = _creditors(m)
    g = 1.0 + rate(m)
    H.debt[live] *= g
    H.credit[live] *= g
    m.Lr.credit *= g
    # repaid out of grain above next year's seed and a year's food, as arrears are (audit-fixes #9)
    keep = m.seed_need[alive] + p.basket_grain * m._ae(alive)
    pay = np.minimum(H.debt[alive], np.maximum(H.grain[alive] - keep, 0.0))
    R = float(pay.sum())
    H.grain[alive] -= pay
    H.debt[alive] -= pay
    _, C = _creditors(m)
    if R > 0 and C > 0:
        f = min(R / C, 1.0)
        H.grain[live] += H.credit[live] * f
        m.Lr.grain += m.Lr.credit * f
        H.credit[live] *= 1.0 - f
        m.Lr.credit *= 1.0 - f
    # debt beyond what the borrower's expected net crop could ever repay is uncollectable and written off
    # (without this, unpaid debt compounds at the interest rate without limit)
    # debt is uncollectable beyond the value of the borrower's repayment capacity in perpetuity (capacity ÷ rate)
    w = H.debt[alive] * p.default_rate
    w = np.maximum(w, H.debt[alive] - capacity(m, alive) / max(rate(m), EPS))
    H.debt[alive] -= w
    _shrink_claims(m, float(w.sum()))
    # absorb floating-point drift (it would otherwise compound at the interest rate)
    live, C = _creditors(m)
    D = float(H.debt[live].sum())
    if C > 0:
        H.credit[live] *= D / C
        m.Lr.credit *= D / C
    m.repaid_year = R
    # the rate moves with the year's excess demand for loans, like a posted price, floored at zero real return
    D_y, S_y = m.credit_DS
    if m.cfg.market_live and S_y > 0:
        chg = float(np.clip(p.lambda_p * (D_y - S_y) / S_y, -p.c_max, p.c_max))
        m.loan_r = max(rate(m) * (1.0 + chg), rate_floor(p))
    m.credit_DS = [0.0, 0.0]


def writeoff(m, hh):
    """Households leaving the region (death of the line, exit, flight, emigration)."""
    H = m.H
    hh = np.asarray(hh, dtype=np.int64)
    if hh.size == 0:
        return
    d, c = float(H.debt[hh].sum()), float(H.credit[hh].sum())
    H.debt[hh] = 0.0
    H.credit[hh] = 0.0
    # the pool loses d of assets and c of liabilities: the net difference is written off on the other side
    if d > c:
        _shrink_claims(m, d - c)
    else:
        live = np.flatnonzero(H.alive[: H.n])
        live = live[~np.isin(live, hh)]
        _shrink(H.debt, live, c - d)


def residual(m):
    H = m.H
    live = np.flatnonzero(H.alive[: H.n])
    d = float(H.debt[live].sum())
    c = float(H.credit[live].sum()) + float(m.Lr.credit.sum())
    return abs(d - c) / max(d + c, 1.0)
