"""Bundle 1a.1 done-criteria tests: register counts, lint on bare literals, empty-world ledger closure."""
import ast
import pathlib

import numpy as np
import pytest

from terra2.register import build_stage1a, Param, Register, EV, STRUCT
from terra2.state import World, rng_streams
from terra2.ledgers import Ledgers, TOL

PKG = pathlib.Path(__file__).resolve().parents[1]
# Files allowed to hold numeric constants with model meaning.
LITERAL_WHITELIST = {"register.py"}
# Literals that carry no model meaning (indices, identities, unit conversions to [0,1]).
ALLOWED = {0, 1, -1, 2, 0.0, 1.0, -1.0, 0.5}


def test_register_counts_and_ceiling():
    R = build_stage1a()
    core, hh = R.check_ceiling("core"), R.check_ceiling("hh")
    assert core["fr"] == 30 and hh["fr"] == 32          # spec v1.2 §3.1
    assert core["pending"] == 0 and hh["pending"] == 0  # Bundle 1a.1 done criterion


def test_every_ev_is_sourced_or_tagged():
    R = build_stage1a()
    for p in R.select("hh"):
        if p.cls == EV:
            assert p.source and p.conf, f"{p.name} lacks a source or confidence tag"
            assert p.lo is not None and p.hi is not None, f"{p.name} lacks a prior range"
        if p.cls == "fr":
            assert p.note, f"{p.name} has no argued centre"


def test_pattern_defining_struct_excluded_from_effective():
    R = Register()
    R.add(Param("t", STRUCT, "obs", value=0.5, sensitive=True, defines_pattern=True))
    assert R.counts()["effective"] == 0


def test_wide_ev_counts_as_free():
    R = Register()
    R.add(Param("narrow", EV, "x", value=1.0, lo=0.8, hi=1.5))
    R.add(Param("wide", EV, "x", value=1.0, lo=0.2, hi=3.0))
    assert R.counts()["ev_wide"] == 1


def test_sensitive_struct_counts():
    R = Register()
    R.add(Param("s", STRUCT, "x", value=1.0, sensitive=True))
    assert R.counts()["effective"] == 1


def test_pending_parameters_block_runs():
    R = Register()
    R.add(Param("x", EV, "r"))
    with pytest.raises(RuntimeError):
        R.assert_ready(["x"])


def _bare_literals(path):
    tree = ast.parse(path.read_text())
    doc_nodes = {id(n.body[0].value) for n in ast.walk(tree)
                 if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body
                 and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) \
                and not isinstance(node.value, bool) and id(node) not in doc_nodes:
            if node.value not in ALLOWED:
                bad.append((path.name, node.lineno, node.value))
    return bad


def test_no_bare_literals_outside_register():
    offenders = []
    for f in PKG.glob("*.py"):
        if f.name in LITERAL_WHITELIST:
            continue
        offenders += [b for b in _bare_literals(f) if not _tol_line(f, b[1])]
    assert not offenders, f"bare numeric literals outside register: {offenders}"


def _tol_line(f, lineno):
    """The ledger tolerance is a numerical convention, declared once and marked."""
    return "TOL = " in f.read_text().splitlines()[lineno - 1]


def test_empty_world_ledgers_close():
    w = World.empty(n_hh=0, n_plots=0, n_lords=0)
    assert w.check_integrity()
    L = Ledgers()
    L.physical.open({"grain": 0.0})
    L.population.open({"serf": 0})
    out = L.check_all({"grain": 0.0}, {"serf": 0})
    assert all(v <= TOL for v in out.values())


def test_physical_ledger_detects_leak():
    L = Ledgers()
    L.physical.open({"grain": 10.0})
    L.physical.move("grain", "env", "hh", 5.0)      # harvest
    L.physical.move("grain", "hh", "env", 2.0)      # consumption
    assert max(L.physical.check({"grain": 13.0}).values()) <= TOL
    assert max(L.physical.check({"grain": 13.5}).values()) > TOL


def test_claims_symmetric():
    L = Ledgers()
    L.claims.create("dues", "lord0", "hh3", 4.0)
    L.claims.settle("dues", "lord0", "hh3", 1.5)
    assert L.claims.check() <= TOL
    assert L.claims.balance()["lord0"] == pytest.approx(2.5)


def test_population_identity():
    L = Ledgers()
    L.population.open({"customary": 100, "landless": 10})
    L.population.moves[("customary", "landless")] += 7
    L.population.births["landless"] += 2
    L.population.deaths["customary"] += 3
    assert max(L.population.check({"customary": 90, "landless": 19}).values()) <= TOL
    assert L.population.decomposition("landless") == {"mobility": 7, "natural": 2, "migration": 0}


def test_fund_time_rejects_negative_slack():
    L = Ledgers()
    L.fund_time.record("labour", 0, [10.0], [8.0], [3.0], [-1.0])
    assert L.fund_time.check() == np.inf


def test_rng_streams_are_independent_and_reproducible():
    a, b = rng_streams(7), rng_streams(7)
    assert a["weather"].random() == b["weather"].random()
    assert rng_streams(7)["weather"].random() != rng_streams(7)["plague"].random()
