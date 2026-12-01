"""Structure-of-arrays state for TERRA v2 Stage 1a (spec v1.2 §1).

Plots sit on a 2-D lattice. Households live in growable arrays with an ``alive`` mask and are compacted
periodically. No behaviour lives here: only layout, growth, integrity checks and categorical codes.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

# Categorical codes (labels, not parameters).
USE_LABELS = ("arable", "pasture", "waste")
USE_ARABLE, USE_PASTURE, USE_WASTE = range(len(USE_LABELS))
STATUS_LABELS = ("serf", "customary", "free", "demesne", "lease_negotiated", "lease_competitive", "vacant")
ST_SERF, ST_CUSTOMARY, ST_FREE, ST_DEMESNE, ST_LEASE_NEG, ST_LEASE_COMP, ST_VACANT = range(len(STATUS_LABELS))
FIX_LABELS = ("fixed", "arbitrary")
FIX_FIXED, FIX_ARBITRARY = range(len(FIX_LABELS))
RULE_LABELS = ("subsistence", "coerced", "competitive")
RULE_SUB, RULE_COERCED, RULE_COMP = range(len(RULE_LABELS))
NO_HOLDER = -1
POP_CATEGORIES = ("serf", "customary", "free", "leaseholder", "landless")
CAT_SERF, CAT_CUSTOMARY, CAT_FREE, CAT_LEASE, CAT_LANDLESS = range(len(POP_CATEGORIES))

_HH_INT = ("adults", "children", "cands", "celibs", "formed", "home", "rule", "hungry_years", "bound_until", "cat",
           "fec_until", "prolet", "lord")
_HH_FLOAT = ("grain", "cloth", "oxen", "sheep", "arrears", "kappa", "sigma", "dcash", "chi", "cover",
             "wage_days", "work_avail", "income", "obligations", "wool", "owed_ua", "owed_rent", "dues_paid", "debt", "credit", "yinc", "ywage")


class Households:
    """Growable structure-of-arrays. Index i is stable until ``compact`` is called."""

    def __init__(self, cap: int, cage_w: int, celage_w: int, chage_w: int):
        self.n = 0
        self.alive = np.zeros(cap, dtype=bool)
        for f in _HH_INT:
            setattr(self, f, np.zeros(cap, dtype=np.int64))
        for f in _HH_FLOAT:
            setattr(self, f, np.zeros(cap))
        # D-22: candidates by single year of age, column a = age cand_entry_age + a; cands is the row total
        self.cage = np.zeros((cap, cage_w), dtype=np.int64)
        # D-23: celibates by single year of age from cand_entry_age; the last column is open (that age and over)
        self.celage = np.zeros((cap, celage_w), dtype=np.int64)
        self.n_take = 0
        # D-25 (1): children by single year of age, column a = age a, up to cand_entry_age - 1
        self.chage = np.zeros((cap, chage_w), dtype=np.int64)   # candidates taken into marriages outside formation this year (cohort measure)

    @property
    def cap(self):
        return self.alive.shape[0]

    def _grow(self, need):
        old = self.cap
        new = max(old * 2, need)
        for f in ("alive",) + _HH_INT + _HH_FLOAT:
            a = getattr(self, f)
            b = np.zeros(new, dtype=a.dtype)
            b[:old] = a
            setattr(self, f, b)
        c = np.zeros((new, self.cage.shape[1]), dtype=np.int64)
        c[:old] = self.cage
        self.cage = c
        c = np.zeros((new, self.celage.shape[1]), dtype=np.int64)
        c[:old] = self.celage
        self.celage = c
        c = np.zeros((new, self.chage.shape[1]), dtype=np.int64)
        c[:old] = self.chage
        self.chage = c

    def ensure(self, cap: int):
        if cap > self.cap:
            self._grow(cap)

    def add(self, k: int) -> np.ndarray:
        if self.n + k > self.cap:
            self._grow(self.n + k)
        idx = np.arange(self.n, self.n + k)
        for f in ("alive",) + _HH_INT + _HH_FLOAT:
            getattr(self, f)[idx] = 0
        self.cage[idx] = 0
        self.celage[idx] = 0
        self.chage[idx] = 0
        self.alive[idx] = True
        self.n += k
        return idx

    def persons(self):
        s = slice(0, self.n)
        return self.adults[s] + self.children[s] + self.cands[s] + self.celibs[s]

    def compact(self) -> np.ndarray:
        """Drop dead households; return the old→new index map (−1 for removed)."""
        keep = np.flatnonzero(self.alive[: self.n])
        remap = np.full(self.n, NO_HOLDER, dtype=np.int64)
        remap[keep] = np.arange(keep.size)
        for f in ("alive",) + _HH_INT + _HH_FLOAT:
            a = getattr(self, f)
            a[: keep.size] = a[keep]
            a[keep.size: self.n] = 0
        self.cage[: keep.size] = self.cage[keep]
        self.cage[keep.size: self.n] = 0
        self.celage[: keep.size] = self.celage[keep]
        self.celage[keep.size: self.n] = 0
        self.chage[: keep.size] = self.chage[keep]
        self.chage[keep.size: self.n] = 0
        self.n = keep.size
        return remap


@dataclass
class Plots:
    n: int
    cell: np.ndarray
    x: np.ndarray
    y: np.ndarray
    estate: np.ndarray
    area: np.ndarray
    quality: np.ndarray
    N: np.ndarray
    use: np.ndarray
    holder: np.ndarray
    status: np.ndarray
    fixity: np.ndarray
    lease_left: np.ndarray
    rent: np.ndarray        # bu/yr on leases
    dues_ua: np.ndarray     # nominal UA/yr
    dues_lab: np.ndarray    # labour-days/yr
    custom_ua: np.ndarray   # customary level of UA dues
    bought: np.ndarray      # free holding last acquired by purchase
    enclosed: np.ndarray
    conv_left: np.ndarray   # years left in a land-use conversion
    dem_hired: np.ndarray   # share of last year's demesne labour that was hired

    @classmethod
    def empty(cls, n: int, side: int) -> "Plots":
        f = lambda: np.zeros(n)
        i = lambda v=0: np.full(n, v, dtype=np.int64)
        cell = np.arange(n)
        return cls(n, cell, cell % side, cell // side, i(), f(), i(), f(), i(USE_ARABLE), i(NO_HOLDER),
                   i(ST_VACANT), i(FIX_FIXED), f(), f(), f(), f(), f(), np.zeros(n, bool), np.zeros(n, bool), f(), f())


@dataclass
class Lords:
    n: int
    F: np.ndarray           # coercive stock per tenant
    grain: np.ndarray
    income: np.ndarray
    income_extra: np.ndarray
    chi: np.ndarray
    levy_pending: np.ndarray  # years since the last un-resisted levy step
    lost: list = field(default_factory=list)

    @classmethod
    def empty(cls, n: int) -> "Lords":
        f = lambda: np.zeros(n)
        return cls(n, f(), f(), f(), f(), f(), np.zeros(n, dtype=np.int64), [])


def rng_streams(seed: int, names=("demography", "weather", "plague", "market", "allocation", "behaviour",
                                  "init", "enclosure", "cand_ages")):
    """Independent random streams (spec §1.1); common random numbers across arms use the same seed."""
    ss = np.random.SeedSequence(seed)
    return {n: np.random.default_rng(s) for n, s in zip(names, ss.spawn(len(names)))}
