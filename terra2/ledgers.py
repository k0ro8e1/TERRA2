"""Ledgers L1-L6 (spec v1.1 §2). Each ledger records flows during a step and checks its identity.

The convention is Godley-Lavoie: every flow has a source and a sink, and closes to tolerance.
Real tolerances are relative to the scale of the flows, so they are scale-free.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np

TOL = 1e-9   # relative closure tolerance (spec §2); a numerical convention, not an economic parameter


def _rel(err: float, scale: float) -> float:
    return abs(err) / max(abs(scale), 1.0)


@dataclass
class PhysicalLedger:
    """L1: for each good, Δ(stocks) = Σ inflows − Σ outflows, with the environment as a sector."""
    opening: dict = field(default_factory=dict)
    flows: dict = field(default_factory=lambda: defaultdict(float))  # (good, source, sink) -> qty
    _gross: dict = field(default_factory=lambda: defaultdict(float))

    def open(self, stocks: dict):
        self.opening = dict(stocks)
        self.flows.clear()
        self._gross.clear()

    def move(self, good: str, source: str, sink: str, qty: float):
        if qty < 0:
            raise ValueError("physical flows are non-negative; reverse source and sink")
        self.flows[(good, source, sink)] += qty
        self._gross[good] += qty

    def check(self, closing: dict) -> dict:
        """Change in the stocks held inside the economy must equal net inflow from 'env'."""
        res = {}
        for good in set(self.opening) | set(closing):
            env_in = sum(q for (g, s, k), q in self.flows.items() if g == good and s == "env")
            env_out = sum(q for (g, s, k), q in self.flows.items() if g == good and k == "env")
            err = (closing.get(good, 0.0) - self.opening.get(good, 0.0)) - (env_in - env_out)
            res[good] = _rel(err, self._gross[good] + abs(self.opening.get(good, 0.0)))
        return res


@dataclass
class ClaimsLedger:
    """L3: claims held at face value on both sides; creditor provisions against equity (spec §2)."""
    claims: dict = field(default_factory=lambda: defaultdict(float))       # (kind, creditor, debtor) -> face
    provisions: dict = field(default_factory=lambda: defaultdict(float))   # creditor -> provision

    def create(self, kind, creditor, debtor, amount):
        self.claims[(kind, creditor, debtor)] += amount

    def settle(self, kind, creditor, debtor, amount):
        key = (kind, creditor, debtor)
        if amount > self.claims[key] * (1 + TOL) + TOL:
            raise ValueError("settling more than is owed")
        self.claims[key] -= amount

    def write_off(self, kind, creditor, debtor):
        key = (kind, creditor, debtor)
        amt = self.claims.pop(key, 0.0)
        self.provisions[creditor] = max(self.provisions[creditor] - amt, 0.0)
        return amt

    def balance(self) -> dict:
        """Assets minus liabilities by sector; their sum is identically zero."""
        bal = defaultdict(float)
        for (kind, cr, dr), v in self.claims.items():
            bal[cr] += v
            bal[dr] -= v
        return dict(bal)

    def check(self) -> float:
        bal = self.balance()
        scale = sum(abs(v) for v in self.claims.values())
        return _rel(sum(bal.values()), scale)


@dataclass
class FundTimeLedger:
    """L2: engaged + structural idle + slack = available, per fund and sub-window."""
    rows: list = field(default_factory=list)

    def record(self, fund: str, window: int, available, engaged, structural, slack):
        self.rows.append((fund, window, np.asarray(available, float), np.asarray(engaged, float),
                          np.asarray(structural, float), np.asarray(slack, float)))

    def check(self) -> float:
        worst = 0.0
        for fund, w, av, en, st, sl in self.rows:
            if np.any(en < 0) or np.any(st < 0) or np.any(sl < 0):
                return np.inf
            err = np.abs(av - (en + st + sl)).max(initial=0.0)
            worst = max(worst, _rel(err, float(np.abs(av).max(initial=0.0))))
        return worst


@dataclass
class PopulationLedger:
    """L4: Tilly identity per category, P' = P + (IC−OC) + (B−D) + (IM−OM)."""
    opening: dict = field(default_factory=dict)
    births: dict = field(default_factory=lambda: defaultdict(float))
    deaths: dict = field(default_factory=lambda: defaultdict(float))
    moves: dict = field(default_factory=lambda: defaultdict(float))   # (from_cat, to_cat) -> n
    migr_in: dict = field(default_factory=lambda: defaultdict(float))
    migr_out: dict = field(default_factory=lambda: defaultdict(float))

    def open(self, counts: dict):
        self.opening = dict(counts)
        for d in (self.births, self.deaths, self.moves, self.migr_in, self.migr_out):
            d.clear()

    def check(self, closing: dict) -> dict:
        res = {}
        for c in set(self.opening) | set(closing):
            ic = sum(n for (f, t), n in self.moves.items() if t == c)
            oc = sum(n for (f, t), n in self.moves.items() if f == c)
            pred = self.opening.get(c, 0) + (ic - oc) + (self.births[c] - self.deaths[c]) \
                + (self.migr_in[c] - self.migr_out[c])
            res[c] = _rel(closing.get(c, 0) - pred, self.opening.get(c, 0))
        return res

    def decomposition(self, category: str = "landless") -> dict:
        """EQ-3: sources of change in a category (mobility by cause is logged by the move-cause tags)."""
        ic = sum(n for (f, t), n in self.moves.items() if t == category)
        oc = sum(n for (f, t), n in self.moves.items() if f == category)
        return {"mobility": ic - oc, "natural": self.births[category] - self.deaths[category],
                "migration": self.migr_in[category] - self.migr_out[category]}


@dataclass
class CouplingLedger:
    """L5: physical quantities × UA prices = book settlements, per market session."""
    pairs: list = field(default_factory=list)

    def record(self, qty: float, price: float, settled_value: float):
        self.pairs.append((qty, price, settled_value))

    def check(self) -> float:
        worst = 0.0
        for q, p, v in self.pairs:
            worst = max(worst, _rel(q * p - v, abs(v)))
        return worst


@dataclass
class NetEnergyLedger:
    """L6: net surplus = gross product energy − seed − feed − subsistence (soft limit; spec §2)."""
    gross: float = 0.0
    seed: float = 0.0
    feed: float = 0.0
    subsistence: float = 0.0
    extraction: float = 0.0

    @property
    def net_surplus(self) -> float:
        return self.gross - self.seed - self.feed - self.subsistence

    @property
    def overdraw(self) -> float:
        """Extraction above net surplus; positive values draw down seed, herd and basket next period."""
        return max(self.extraction - self.net_surplus, 0.0)


@dataclass
class Ledgers:
    physical: PhysicalLedger = field(default_factory=PhysicalLedger)
    claims: ClaimsLedger = field(default_factory=ClaimsLedger)
    fund_time: FundTimeLedger = field(default_factory=FundTimeLedger)
    population: PopulationLedger = field(default_factory=PopulationLedger)
    coupling: CouplingLedger = field(default_factory=CouplingLedger)
    energy: NetEnergyLedger = field(default_factory=NetEnergyLedger)

    def check_all(self, closing_stocks: dict, closing_pop: dict) -> dict:
        out = {"L1": max(self.physical.check(closing_stocks).values(), default=0.0),
               "L2": self.fund_time.check(),
               "L3": self.claims.check(),
               "L4": max(self.population.check(closing_pop).values(), default=0.0),
               "L5": self.coupling.check()}
        bad = {k: v for k, v in out.items() if not v <= TOL}
        if bad:
            raise AssertionError(f"ledger identity failed: {bad}")
        return out
