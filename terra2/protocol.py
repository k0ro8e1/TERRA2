"""Freeze, look budget and exploratory flag (spec v1.2 §5, §6; D-2).

A confirmatory look is allowed only on a frozen register and code tree. The freeze hash covers the register
values and the source of every module. Each look is logged; the look budget (D-2) is two: the reduced
confirmatory run now, and the full-size definitive run later, whose result supersedes this one.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import time

from .register import build_stage1a, CONST

PKG = pathlib.Path(__file__).resolve().parent
LOOK_BUDGET = ("reduced_confirmatory", "full_definitive")


def freeze_hash(overrides=None):
    R = build_stage1a()
    vals = {n: p.value for n, p in sorted(R.params.items())}
    vals.update(overrides or {})
    h = hashlib.sha256(json.dumps(vals, sort_keys=True, default=str).encode())
    for f in sorted(PKG.glob("*.py")):
        h.update(f.read_bytes())
    return h.hexdigest()[: CONST["hash_len"]]


def log_look(kind, path, meta):
    if kind not in LOOK_BUDGET:
        raise ValueError(f"unknown look {kind}; budget is {LOOK_BUDGET}")
    path = pathlib.Path(path)
    book = json.loads(path.read_text()) if path.exists() else []
    if any(b["kind"] == kind for b in book):
        raise RuntimeError(f"look '{kind}' already used: one look only")
    book.append({"kind": kind, "time": time.strftime("%Y-%m-%d %H:%M"), "hash": freeze_hash(), **meta})
    path.write_text(json.dumps(book, indent=2))
    return book[-1]
