"""The external market (D-14, branch `open-economy`).

The model is one region, so the world beyond it is supposed, not modelled: world prices are exogenous and the
region is a price-taker. That makes it an open system.
* **World prices.** Grain is the numéraire. The composite's world price starts at its t = 0 internal relative
  price and moves as an AR(1) in logs (`world_sd`, `world_rho`). Wool's world price is `wool_value_share` of a
  composite unit's value per kg of wool in it. Imports (wine, spices, silks, salt, iron) are priced in composite
  units at the world composite price.
* **Transport and transaction wedge.** `trade_cost` (τ) applies on each side: exports fetch the world price
  × (1 − τ), imports cost × (1 + τ).
* **Goods market.** Offers left unmatched inside the region trade outside at the world terms less the wedge
  (grain out for the composite, the composite out for grain). The internal relative price is held inside the
  arbitrage band [pc_w (1 − τ)/(1 + τ), pc_w (1 + τ)/(1 − τ)].
* **Wool** (with D-15, the town buys first): a household sells the wool it cannot work itself next year (beyond
  its by-employment capacity); lords sell theirs. The rest of the town's purchase goes abroad.
"""
from __future__ import annotations

import numpy as np

from .register import CONST

EPS = CONST["eps"]


def init_world(m):
    m.pc_world = float(m.pc0)
    m.world_z = 0.0


def annual(m):
    """Move world prices one year."""
    p, rng = m.p, m.rng["market"]
    m.world_z = p.world_rho * m.world_z + p.world_sd * rng.standard_normal()
    m.pc_world = float(m.pc0 * np.exp(m.world_z))


def band(m):
    t = m.p.trade_cost
    return m.pc_world * (1.0 - t) / (1.0 + t), m.pc_world * (1.0 + t) / (1.0 - t)


def clamp_prices(m):
    """Arbitrage keeps the internal relative price pc/pg inside the band; the index stays renormalised."""
    lo, hi = band(m)
    rel = m.pc / max(m.pg, EPS)
    if rel < lo or rel > hi:
        rel = min(max(rel, lo), hi)
        idx = m.wg_weight * 1.0 + m.wc_weight * rel
        m.pg, m.pc = 1.0 / idx, rel / idx


def wool_price(m):
    """World wool price in grain per kg: its share of a composite unit's value, per kg of wool in the unit."""
    return m.p.wool_value_share * m.pc_world / m.p.wool_per_cloth


def wool_own_value(m):
    """Grain value of a kg of wool used at home: the composite labour it saves, at the slack wage."""
    from .market import slack_wage
    p = m.p
    return p.second_good_labour * p.wool_saving / p.wool_per_cloth * slack_wage(m)


def sell_wool(m, alive):
    """Annual, after shearing: the town buys first (D-15), the rest is exported where that beats home use."""
    H, p = m.H, m.p
    t = p.trade_cost
    px = wool_price(m) * (1.0 - t)                 # export parity: what a seller gets
    from . import town as _town
    # what a household can work itself next year has home value; only the rest is for sale (its own value is
    # nothing, it cannot be worked)
    cap = p.byemp_days * m._workers(alive) / 2
    keep = cap / (p.second_good_labour * (1.0 - p.wool_saving)) * p.wool_per_cloth
    hh = np.maximum(H.wool[alive] - keep, 0.0)
    lw = np.maximum(m.Lr.wool, 0.0) if m.lords_on else np.zeros(1)
    offered = float(hh.sum() + lw.sum())
    bought = _town.buy_wool(m, offered, px) if hasattr(m, "T") else 0.0
    f_town = bought / offered if offered > 0 else 0.0
    # the town pays in composite at the internal price; the rest goes abroad for grain
    H.cloth[alive] += hh * f_town * px / max(m.pc / m.pg, EPS)
    H.grain[alive] += hh * (1.0 - f_town) * px
    if m.lords_on:
        m.Lr.cloth += lw * f_town * px / max(m.pc / m.pg, EPS)
        m.Lr.grain += lw * (1.0 - f_town) * px
        m.Lr.wool -= lw
    H.wool[alive] -= hh
    exported = offered - bought
    m.flow["grain_in"] += exported * px
    m.wool_export = exported
