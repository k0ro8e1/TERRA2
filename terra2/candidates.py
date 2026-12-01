"""D-22: candidates with real ages.

Candidates (unmarried adults who may still marry) are held per household by single year of age in ``H.cage``:
column a holds those aged ``cand_entry_age + a``. ``H.cands`` stays as the row total, so every other mechanism
(labour, consumption, mortality totals) reads it unchanged. The width of ``cage`` is the span from
``cand_entry_age`` to ``fecund_end_age``: a candidate still unmarried at the end of fecundity can no longer form
a family and becomes a lifelong celibate, so late marriage and celibacy are now two outcomes of one waiting
process rather than a computed wait that could exceed a lifetime.
"""
from __future__ import annotations

import numpy as np


def width(p) -> int:
    return int(round(p.fecund_end_age - p.cand_entry_age))


def celib_width(p) -> int:
    """D-23: celibates are tracked from cand_entry_age to celib_top_age, the last column open-ended. Mortality
    depends only on being under or over fecund_end_age, so the top age changes reporting, not behaviour."""
    from .register import CONST
    return int(round(CONST["celib_top_age"] - p.cand_entry_age)) + 1


def min_col(p) -> int:
    """First age column at which marriage is possible (marr_min_age)."""
    return int(round(p.marr_min_age - p.cand_entry_age))


def ready(m, alive):
    """Candidates per household at or above the marriageable age."""
    return m.H.cage[alive, min_col(m.p):].sum(1)


def age_of(p, col):
    return p.cand_entry_age + np.asarray(col, float)


def init_ages(m, idx, rng):
    """Initial candidates get ages from the stationary distribution of a constant readiness hazard (the waiting
    time a candidate has already spent), truncated at the end of fecundity."""
    H, p = m.H, m.p
    w = H.cage.shape[1]
    h = 1.0 / (p.marr_age_ready - p.marr_min_age)
    a0 = int(round(p.marr_min_age - p.cand_entry_age))
    pr = (1.0 - h) ** np.maximum(np.arange(w) - a0, 0)
    pr /= pr.sum()
    n = H.cands[idx]
    rows = np.repeat(idx, n)
    cols = rng.choice(w, size=rows.size, p=pr)
    np.add.at(H.cage, (rows, cols), 1)


def add_entrants(H, ids, k):
    """Children coming of age join as candidates of the youngest age."""
    H.cage[ids, 0] += k
    H.cands[ids] += k


def kill(H, alive, pr, rng):
    """Mortality on candidates, cell by cell, at each household's probability; returns deaths per household."""
    c = H.cage[alive]
    pr = np.broadcast_to(np.clip(np.asarray(pr, float), 0.0, 1.0), (c.shape[0],))
    k = rng.binomial(c, pr[:, None] * np.ones((1, c.shape[1])))
    H.cage[alive] = c - k
    tot = k.sum(1)
    H.cands[alive] -= tot
    return tot


def age_one_year(H, alive):
    """Everyone ages a year; candidates reaching the end of fecundity unmarried become celibates of that age.
    Celibates age too (the last column is open). Returns the number aged out per household."""
    e = H.celage[alive]
    e[:, -1] += e[:, -2]
    e[:, 1:-1] = e[:, :-2].copy()
    e[:, 0] = 0
    c = H.cage[alive]
    out = c[:, -1].copy()
    c[:, 1:] = c[:, :-1].copy()
    c[:, 0] = 0
    H.cage[alive] = c
    w = c.shape[1]
    e[:, w] += out            # celibate column w = age cand_entry_age + w = fecund_end_age
    H.celage[alive] = e
    H.cands[alive] -= out
    H.celibs[alive] += out
    return out


def to_celibate(H, alive, k2):
    """Candidates choosing celibacy, by age cell (n × cage width), keep their ages as celibates."""
    H.celage[alive, : k2.shape[1]] += k2
    H.celibs[alive] += k2.sum(1)


def kill_celibs(H, alive, pr_young, pr_old, fecund_col, rng):
    """D-23: celibates die at the young-adult rate below the end of fecundity and the older-adult rate from it,
    by their own age (no longer by the household couple's fertile years). pr_* may be per household."""
    e = H.celage[alive]
    n, w = e.shape
    young = (np.arange(w) < fecund_col)[None, :]
    py = np.broadcast_to(np.clip(np.asarray(pr_young, float), 0.0, 1.0), (n,))[:, None]
    po = np.broadcast_to(np.clip(np.asarray(pr_old, float), 0.0, 1.0), (n,))[:, None]
    k = rng.binomial(e, np.where(young, py, po))
    H.celage[alive] = e - k
    tot = k.sum(1)
    H.celibs[alive] -= tot
    return tot


def take_celib(H, hh, rng):
    """One celibate of a random age from each household in hh (a celibate heir becomes head)."""
    for h in hh:
        row = H.celage[h]
        a = int(rng.choice(row.size, p=row / row.sum()))
        row[a] -= 1
    np.subtract.at(H.celibs, hh, 1)


def take_random(H, donors, rng, a0=0):
    """Remove one candidate for each entry of ``donors`` (repeats allowed) for a marriage: a random one of
    marriageable age (column >= a0) when the household has any, else a random one of any age; return the age
    columns removed."""
    cols = np.empty(len(donors), dtype=np.int64)
    for j, h in enumerate(donors):
        row = H.cage[h]
        w = row.astype(float)
        if w[a0:].sum() > 0:
            w[:a0] = 0.0
        a = int(rng.choice(row.size, p=w / w.sum()))
        row[a] -= 1
        cols[j] = a
    np.subtract.at(H.cands, donors, 1)
    H.n_take += len(donors)
    return cols


def take_k(H, hh, k, rng, a0=0):
    """Remove k[i] candidates from household hh[i]; return a list of age-column arrays."""
    out = []
    for h, n in zip(hh, k):
        out.append(take_random(H, np.full(int(n), h), rng, a0) if n > 0 else np.zeros(0, dtype=np.int64))
    return out


def merge(H, a, b):
    H.cage[a] += H.cage[b]
    H.cage[b] = 0
    H.celage[a] += H.celage[b]
    H.celage[b] = 0
    H.chage[a] += H.chage[b]
    H.chage[b] = 0


def check(H) -> float:
    """Largest |row total − count| for candidates and celibates over live households (should be 0)."""
    live = np.flatnonzero(H.alive[: H.n])
    if live.size == 0:
        return 0.0
    return float(max(np.abs(H.cage[live].sum(1) - H.cands[live]).max(),
                     np.abs(H.celage[live].sum(1) - H.celibs[live]).max(), (H.celage[live] < 0).sum(),
                     (H.cage[live] < 0).sum(), np.abs(H.chage[live].sum(1) - H.children[live]).max(),
                     (H.chage[live] < 0).sum()))


# ---------------------------------------------------------------------------------------------------------
# D-25 (1): children with real ages. They are born at age 0, die at m_child a year, and become candidates (or
# vocational celibates) on reaching cand_entry_age, so every child spends exactly that many years as a child,
# as the child mortality calibration assumes.

def child_width(p) -> int:
    return int(round(p.cand_entry_age))


def init_child_ages(H, idx, rng):
    """Initial children spread evenly over ages 0 to cand_entry_age - 1."""
    w = H.chage.shape[1]
    rows = np.repeat(idx, H.children[idx])
    np.add.at(H.chage, (rows, rng.integers(0, w, rows.size)), 1)


def add_births(H, ids, k):
    H.chage[ids, 0] += k
    H.children[ids] += k


def kill_children(H, alive, pr, rng):
    c = H.chage[alive]
    pr = np.broadcast_to(np.clip(np.asarray(pr, float), 0.0, 1.0), (c.shape[0],))
    k = rng.binomial(c, pr[:, None] * np.ones((1, c.shape[1])))
    H.chage[alive] = c - k
    tot = k.sum(1)
    H.children[alive] -= tot
    return tot


def age_children(H, alive):
    """Children age a year; those reaching cand_entry_age leave childhood. Returns their number."""
    c = H.chage[alive]
    out = c[:, -1].copy()
    c[:, 1:] = c[:, :-1].copy()
    c[:, 0] = 0
    H.chage[alive] = c
    H.children[alive] -= out
    return out


def take_eldest_child(H, hh):
    """The eldest child of each household in hh becomes its head."""
    for h in hh:
        row = H.chage[h]
        a = int(np.flatnonzero(row)[-1])
        row[a] -= 1
    np.subtract.at(H.children, hh, 1)
