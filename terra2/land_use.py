"""Arable-to-pasture conversion (D-10, branch `pastoral`).

Each year whoever works a plot compares its value as arable with its value as sheep pasture and converts when the
gain clears a hurdle:
* arable: expected net crop less the labour it needs, costed at the day wage (lords, who hire) or at the wage
  times the employment rate (households, who use their own labour first);
* pasture: wool from `sheep_per_acre` sheep at the composite's price in grain, plus the flock's natural increase
  eaten as mutton, less herding labour (`herd_days_sheep` days a sheep a year), costed the same way;
* arable is charged for the pasture its draught oxen need (oxen per acre × pasture per ox), valued as pasture.
So when labour is dear and grain cheap, land goes to grass and labour demand falls; when labour is cheap and grain
dear, grass is ploughed up. Customary and serf plots lie in the open fields and cannot be converted by one tenant;
they can once enclosed. Free, leased and demesne land can. The hurdle `conv_hurdle` (a share of the arable value)
stands for the years of lost output while grass establishes, or while ley is broken.
"""
from __future__ import annotations

import numpy as np

from .register import CONST
from .state import USE_ARABLE, USE_PASTURE, ST_FREE, ST_LEASE_COMP, ST_LEASE_NEG, ST_DEMESNE, NO_HOLDER

EPS = CONST["eps"]


def _values(m, plots, own):
    """(arable value, pasture value) per plot in grain for a year; own: worked by the holder's own labour."""
    p, P = m.p, m.P
    ymax = np.array([p.Y_max_q1, p.Y_max_q2, p.Y_max_q3])[P.quality[plots]]
    crop_share = 1.0 - p.fallow_share
    y = ymax * m.ysat(P.N[plots]) * crop_share * P.area[plots]
    y = np.where(own, y * p.peasant_yield_ratio, y)
    crop = np.maximum(y - p.seed_per_acre * crop_share * P.area[plots], 0.0)
    cost_day = np.where(own, m.wage * getattr(m, "emp_rate", 0.0), m.wage)
    v_ar = crop - p.total_days_acre * crop_share * P.area[plots] * cost_day
    sheep = p.sheep_per_acre * P.area[plots]
    wool = sheep * p.wool_per_sheep / p.wool_per_cloth * m.pc / max(m.pg, EPS)
    mutton = sheep * p.herd_growth_sheep * p.sheep_food_bu          # the flock's natural increase, eaten
    dairy = p.dairy_bu_acre * P.area[plots]                          # D-17
    v_pa = wool + mutton + dairy - (sheep * p.herd_days_sheep + p.dairy_days_acre * P.area[plots]) * cost_day
    # an arable acre needs draught oxen, and oxen need pasture: charge arable for the pasture it ties up
    k = p.oxen_per_team / p.acres_per_team * p.pasture_per_ox * crop_share
    v_ar = v_ar - k * v_pa
    return v_ar, v_pa


def convert(m):
    P, p = m.P, m.p
    free_use = (P.status == ST_FREE) | (P.status == ST_LEASE_COMP) | (P.status == ST_LEASE_NEG) \
        | (P.status == ST_DEMESNE) | P.enclosed
    cand = np.flatnonzero(free_use & ((P.use == USE_ARABLE) | (P.use == USE_PASTURE)))
    if cand.size == 0:
        return
    own = (P.holder[cand] != NO_HOLDER) & (P.status[cand] != ST_DEMESNE)
    v_ar, v_pa = _values(m, cand, own)
    hurdle = p.conv_hurdle * np.maximum(np.abs(v_ar), np.abs(v_pa))
    to_pa = (P.use[cand] == USE_ARABLE) & (v_pa - v_ar > hurdle)
    to_ar = (P.use[cand] == USE_PASTURE) & (v_ar - v_pa > hurdle)
    P.use[cand[to_pa]] = USE_PASTURE
    P.use[cand[to_ar]] = USE_ARABLE
    m.counters["to_pasture"] = m.counters.get("to_pasture", 0) + int(to_pa.sum())
    m.counters["to_arable"] = m.counters.get("to_arable", 0) + int(to_ar.sum())
