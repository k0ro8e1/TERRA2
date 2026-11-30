"""Royal taxation (D-9, branch `taxation`).

The Crown is outside the region: what it takes leaves (flow `tax`), as war spending abroad. Two taxes:
* **Lay subsidy (fifteenth and tenth).** In a year when Parliament grants one (probability `subsidy_freq`), lay
  households and lay lords pay on their moveables (grain, composite, livestock) above an exemption. From the first
  levy the region's total is fixed in money, as the 1334 quotas were. After that the same nominal sum is shared
  among whoever is left, in proportion to moveables, so the burden per head rises when population falls and
  erodes only with inflation. Church estates pay a clerical tenth of their year's tithe and rent income in the
  same years.
* **Poll taxes (1377, 1379, 1380–81).** At 29, 31 and 32 years after the pandemic, every person of candidate age
  or older pays `poll_days` × the day wage (4d. in 1377, about a day's wage; 12d. in 1380), as far as their
  grain allows.
"""
from __future__ import annotations

import numpy as np

from .register import CONST

EPS = CONST["eps"]
POLL_YEARS = CONST["poll_years"]   # years after the pandemic: day wages per adult (4d, graded, 12d)


def moveables(m, alive):
    H, p = m.H, m.p
    return (np.maximum(H.grain[alive], 0.0) + H.cloth[alive] * m.pc / max(m.pg, EPS)
            + H.oxen[alive] * p.ox_food_bu + H.sheep[alive] * p.sheep_food_bu)


def _take(m, alive, due):
    H = m.H
    paid = np.minimum(due, np.maximum(H.grain[alive], 0.0))
    H.grain[alive] -= paid
    return float(paid.sum())


def annual(m, alive):
    """Called at Michaelmas, after the harvest settlement."""
    p, H, rng = m.p, m.H, m.rng["behaviour"]
    total = 0.0
    nominal = max(m.pg * m.P_level, EPS)
    if rng.random() < p.subsidy_freq:
        mv = moveables(m, alive)
        exempt = p.tax_exempt * p.basket_grain * m._ae(alive)
        base = np.maximum(mv - exempt, 0.0)
        lay = ~getattr(m.Lr, "church", np.zeros(m.Lr.grain.size, bool)) if m.lords_on else None
        lbase = np.maximum(m.Lr.grain, 0.0) * lay if m.lords_on else np.zeros(1)
        B = float(base.sum() + lbase.sum())
        if not hasattr(m, "tax_quota_ua"):              # the first levy sets the quota, fixed in money
            m.tax_quota_ua = p.subsidy_rate * B * nominal
        Q_grain = min(m.tax_quota_ua / nominal, B)
        if B > 0:
            total += _take(m, alive, base * Q_grain / B)
            if m.lords_on:
                lt = np.minimum(lbase * Q_grain / B, np.maximum(m.Lr.grain, 0.0))
                m.Lr.grain -= lt
                total += float(lt.sum())
        if m.lords_on and hasattr(m.Lr, "tithe_in"):
            ch = m.Lr.church
            inc = (m.Lr.tithe_in + m.Lr.rent_in + m.Lr.dues_in) * ch
            ct = np.minimum(p.clerical_tenth * inc, np.maximum(m.Lr.grain, 0.0))
            m.Lr.grain -= ct
            total += float(ct.sum())
    pand = [e[0] for e in m.events if e[1] == "pandemic"]
    if pand and (m.year - pand[0]) in POLL_YEARS:
        heads = H.adults[alive] + H.cands[alive] + H.celibs[alive]
        total += _take(m, alive, heads * POLL_YEARS[m.year - pand[0]] * p.poll_days * m.wage)
    m.flow["tax"] = m.flow.get("tax", 0.0) + total
