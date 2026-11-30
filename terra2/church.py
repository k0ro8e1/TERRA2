"""Church lands and the tithe (D-8, branch `tithe-church`).

* A share of estates are ecclesiastical (monasteries, bishoprics, appropriated rectories). They are lords like any
  other (dues, rents, demesne, the D-3 spending rule), but they also receive the tithe.
* Tithe: a tenth of the gross crop, taken in the field before wages and dues, from every peasant harvest and from
  lay lords' demesne harvests (church demesne is exempt). The tithe of each estate's land goes to an ecclesiastical
  estate: its own if it is one, else one assigned at the start (the parish's appropriator).
* The church gives alms: a share of the tithe received is set aside and paid each quarter to households short of
  food, pro rata to their shortfall. The rest is church income and is spent like any lord's.
Nothing here is exogenous: the tithe is a transfer to agents in the model, who spend it there.
"""
from __future__ import annotations

import numpy as np

from .register import CONST

EPS = CONST["eps"]


def init_church(m):
    """Mark ecclesiastical estates and assign each estate's tithe to one."""
    p, rng = m.p, m.rng["init"]
    nl = m.n_lords
    ch = rng.random(nl) < p.church_land_share
    if nl >= 2 and not ch.any():
        ch[rng.integers(nl)] = True
    m.Lr.church = ch
    eccl = np.flatnonzero(ch)
    m.tithe_to = np.where(ch, np.arange(nl), eccl[rng.integers(0, eccl.size, nl)]) if eccl.size else np.arange(nl)
    m.Lr.alms = np.zeros(nl)
    m.Lr.tithe_in = np.zeros(nl)


def collect(m, alive):
    """Tithe on this year's harvest, in the field (called right after the harvest)."""
    m.flow_tithe = 0.0
    if not m.lords_on or not getattr(m.Lr, "church", np.zeros(0)).any():
        return
    H, p = m.H, m.p
    t_h = np.minimum(p.tithe_rate * m.harvest[alive], np.maximum(H.grain[alive], 0.0))
    H.grain[alive] -= t_h
    est = m.tithe_to[np.clip(H.lord[alive], 0, m.n_lords - 1)]
    rec = np.bincount(est, t_h, m.n_lords).astype(float)
    lay = ~m.Lr.church
    t_l = np.minimum(p.tithe_rate * m.Lr.harvest * lay, np.maximum(m.Lr.grain, 0.0))
    m.Lr.grain -= t_l
    rec += np.bincount(m.tithe_to, t_l, m.n_lords)
    m.Lr.grain += rec * (1.0 - p.alms_share)
    m.Lr.alms += rec * p.alms_share
    m.Lr.tithe_in[:] = rec
    m.flow_tithe = float(rec.sum())


def alms(m, alive, need_target):
    """Each quarter the alms fund is paid out to households short of food, pro rata to the shortfall."""
    if not m.lords_on or not hasattr(m.Lr, "alms"):
        return
    fund = float(m.Lr.alms.sum())
    if fund <= 0:
        return
    H = m.H
    short = np.maximum(need_target - H.grain[alive], 0.0)
    S = float(short.sum())
    if S <= 0:
        return
    pay = min(fund, S)
    H.grain[alive] += short * (pay / S)
    m.Lr.alms *= 1.0 - pay / fund
