"""Structure-of-arrays state for TERRA v2 Stage 1a (spec v1.1 §1).

Plots sit on a 2-D lattice so that local quantities (p_c) are defined. Households, plots and lords
are numpy arrays indexed by id. No behaviour lives here: only layout, sizes and integrity checks.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

# Categorical codes. These are labels, not parameters.
USE_ARABLE, USE_PASTURE, USE_FALLOW = 0, 1, 2
STATUS_LABELS = ("serf", "customary", "free", "demesne", "lease_negotiated", "lease_competitive")
ST_SERF, ST_CUSTOMARY, ST_FREE, ST_DEMESNE, ST_LEASE_NEG, ST_LEASE_COMP = range(len(STATUS_LABELS))
FIX_FIXED, FIX_ARBITRARY = 0, 1
NO_HOLDER = -1
GOODS = ("grain", "second_good", "wool", "nutrient", "labour_days")
POP_CATEGORIES = ("serf", "customary", "free", "leaseholder", "landless", "servant", "lord")


@dataclass
class Plots:
    n: int
    x: np.ndarray
    y: np.ndarray
    area: np.ndarray
    quality: np.ndarray
    nutrient: np.ndarray
    use: np.ndarray
    holder: np.ndarray       # household id or NO_HOLDER
    lord: np.ndarray         # lord id
    status: np.ndarray
    fixity: np.ndarray
    lease_left: np.ndarray   # quarters remaining

    @classmethod
    def empty(cls, n: int) -> "Plots":
        side = int(np.ceil(np.sqrt(max(n, 1))))
        idx = np.arange(n)
        f = lambda: np.zeros(n)
        i = lambda v: np.full(n, v, dtype=np.int64)
        return cls(n, idx % side, idx // side, f(), f(), f(), i(USE_ARABLE), i(NO_HOLDER), i(0),
                   i(ST_CUSTOMARY), i(FIX_FIXED), f())


@dataclass
class Households:
    n: int
    alive: np.ndarray
    size: np.ndarray          # adult-equivalents (1a-core); members tracked separately in 1a-HH
    grain: np.ndarray
    second_good: np.ndarray
    oxen: np.ndarray
    sheep: np.ndarray
    arrears: np.ndarray
    kappa: np.ndarray
    sigma: np.ndarray
    chi: np.ndarray
    d_cash: np.ndarray

    @classmethod
    def empty(cls, n: int) -> "Households":
        f = lambda: np.zeros(n)
        return cls(n, np.ones(n, dtype=bool), f(), f(), f(), f(), f(), f(), f(), f(), f(), f())


@dataclass
class Lords:
    n: int
    force: np.ndarray        # coercive stock per tenant (scale-free, RV-f9)
    income: np.ndarray
    pol_acc: np.ndarray
    chi_l: np.ndarray
    grain: np.ndarray

    @classmethod
    def empty(cls, n: int) -> "Lords":
        f = lambda: np.zeros(n)
        return cls(n, f(), f(), f(), f(), f())


@dataclass
class World:
    plots: Plots
    hh: Households
    lords: Lords
    S_v: float = 0.0
    C_l: float = 0.0
    price: dict = field(default_factory=lambda: {"grain": 0.0, "second_good": 0.0, "wage": 0.0})
    P_level: float = 1.0
    t: int = 0               # quarter index
    events: list = field(default_factory=list)

    @classmethod
    def empty(cls, n_hh: int, n_plots: int, n_lords: int) -> "World":
        return cls(Plots.empty(n_plots), Households.empty(n_hh), Lords.empty(n_lords))

    def check_integrity(self):
        p = self.plots
        assert np.all((p.holder == NO_HOLDER) | ((p.holder >= 0) & (p.holder < self.hh.n))), "bad holder id"
        assert np.all((p.lord >= 0) & (p.lord < max(self.lords.n, 1))), "bad lord id"
        assert np.all(p.area >= 0) and np.all(p.nutrient >= 0), "negative plot stock"
        for name in ("grain", "second_good", "oxen", "sheep"):
            assert np.all(getattr(self.hh, name) >= 0), f"negative household {name}"
        assert np.all((self.hh.kappa >= 0) & (self.hh.kappa <= 1)), "kappa out of [0,1]"
        return True

    def log_event(self, kind: str, **info):
        self.events.append({"t": self.t, "kind": kind, **info})


def rng_streams(seed: int, names=("demography", "weather", "plague", "market", "allocation", "behaviour")):
    """Independent random streams (spec §1.1); common random numbers across arms use the same seed."""
    ss = np.random.SeedSequence(seed)
    return {n: np.random.default_rng(s) for n, s in zip(names, ss.spawn(len(names)))}
