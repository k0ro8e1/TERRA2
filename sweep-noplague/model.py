"""Sweep wrapper for TERRA2 (branch lord-demand), plague-off viability sweep.

run(params) -> dict of scalars. Pure, deterministic given params (the model's RNG streams are seeded
from params["seed"]). Does not modify anything under terra2/; model exceptions propagate.
"""
import sys

_ROOT = "/home/claude/terra2"
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np

from terra2.model import Model, Config
from terra2.register import build_stage1a, FR, EV, CONST
from terra2.experiments import _consistency

# ---------------------------------------------------------------- precomputed, param-independent
_R = build_stage1a()
FACTORS = {p.name: p for p in _R.select("core") if p.cls in (FR, EV) and p.lo is not None}
CENTRE = {n: float(p.value) for n, p in FACTORS.items()}
SWITCHES = ("open_economy", "demand_extraction", "land_use_live", "credit", "lord_spend")
RUN_KEYS = {"seed": 0, "years": 400, "n_hh": 1000, "plague": False}
ARM, CORNER = "a", "en"
LEDGER_TOL = CONST["ledger_tol"]          # 1e-9
TREND_WIN = 50                            # wage_basket_trend window (years)
SETTLE_WIN = 10                           # ys_settled window (last burn-in years)


def baseline():
    """Full baseline parameter dict (centre values, run keys, switches on)."""
    d = dict(CENTRE)
    d.update(RUN_KEYS)
    d.update({s: True for s in SWITCHES})
    return d


def _to_bool(v, name):
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, float, np.integer, np.floating)) and float(v) in (0.0, 1.0):
        return bool(v)
    raise ValueError(f"{name} must be a bool (or 0/1), got {v!r}")


def _to_int(v, name, lo):
    if isinstance(v, (bool, np.bool_)) or float(v) != int(float(v)):
        raise ValueError(f"{name} must be an integer, got {v!r}")
    v = int(float(v))
    if v < lo:
        raise ValueError(f"{name} must be >= {lo}, got {v}")
    return v


def _mean(x):
    """Mean over finite years; NaN only if no year is finite (counted in nan_years_* flags)."""
    x = np.asarray(x, float)
    f = np.isfinite(x)
    return float(x[f].mean()) if f.any() else float("nan")


def _median(x):
    x = np.asarray(x, float)
    f = np.isfinite(x)
    return float(np.median(x[f])) if f.any() else float("nan")


def build_config(params: dict) -> Config:
    unknown = set(params) - set(FACTORS) - set(RUN_KEYS) - set(SWITCHES)
    if unknown:
        raise ValueError(f"unknown parameter(s) (only fr/ev factors, run keys and switches allowed): "
                         f"{sorted(unknown)}")
    ov = {}
    for n in FACTORS:
        v = float(params.get(n, CENTRE[n]))
        if not np.isfinite(v):
            raise ValueError(f"parameter {n} is not finite: {v!r}")
        ov[n] = v
    _consistency(ov, _R)                  # holding-class / quality-share rescaling; a1..a3 >= 0
    seed = _to_int(params.get("seed", RUN_KEYS["seed"]), "seed", 0)
    years = _to_int(params.get("years", RUN_KEYS["years"]), "years", 1)
    n_hh = _to_int(params.get("n_hh", RUN_KEYS["n_hh"]), "n_hh", 1)
    plague = _to_bool(params.get("plague", RUN_KEYS["plague"]), "plague")
    sw = {s: _to_bool(params.get(s, True), s) for s in SWITCHES}
    return Config(arm=ARM, corner=CORNER, n_hh=n_hh, years=years, seed=seed, plague=plague,
                  overrides=ov, **sw)


def summarise(m, years) -> dict:
    floor = float(m.p.viability_floor)
    pop = np.asarray(m.rec["pop"], float)
    bpop = np.asarray(m.burn["pop"], float)
    pop_start, pop0 = float(m.pop_start), float(m.pop0)
    if pop.size == 0:
        raise RuntimeError("model recorded no run years")
    if not (pop_start > 0 and pop0 > 0):
        raise RuntimeError(f"non-positive reference population: pop_start={pop_start}, pop0={pop0}")
    if (pop < 0).any() or (bpop < 0).any():
        raise RuntimeError("negative population recorded")

    ledger_max = float(max(m.ledger_res.values()))
    ledgers_ok = all(v <= LEDGER_TOL for v in m.ledger_res.values())
    burn_min = float(bpop.min()) if bpop.size else pop_start
    run_min = float(pop.min())
    burn_min_rel = burn_min / pop_start
    run_min_rel = run_min / pop0
    ok_burn = burn_min >= floor * pop_start
    ok_run = run_min >= floor * pop0
    viable = ok_burn and ok_run and ledgers_ok
    viable_start = (min(burn_min, run_min) >= floor * pop_start) and ledgers_ok
    if viable:
        fail_phase = 0
    elif not ok_burn:
        fail_phase = 1
    elif not ok_run:
        fail_phase = 2
    else:
        fail_phase = 3                    # ledgers only

    rec = m.rec
    ys = np.asarray(rec["yield_seed"], float)
    bys = np.asarray(m.burn["yield_seed"], float)
    n = pop.size
    wb = np.asarray(rec["wage_basket"], float)
    w = min(TREND_WIN, n)
    wb0, wb1 = _mean(wb[:w]), _mean(wb[-w:])
    town_share = np.asarray(rec["pop_town"], float) / np.where(pop > 0, pop, np.nan)

    series = {"town_share": town_share, "marr_age": rec["marr_age"], "celib": rec["celib_share"],
              "landless": rec["landless_share"], "spoil": rec["spoil_share"], "export": rec["export_share"],
              "output_pc": rec["output_pc"], "arable": rec["arable_share"], "dues": rec["dues_share"],
              "wage_basket": wb, "yield_seed": ys, "town_income_gap": rec["town_income_gap"]}
    out = {
        "viable": float(viable),
        "viable_start": float(viable_start),
        "burn_min_rel": burn_min_rel,
        "run_min_rel": run_min_rel,
        "min_rel": min(burn_min_rel, run_min_rel),
        "final_rel": float(pop[-1]) / pop0,
        "t0_rel": pop0 / pop_start,
        "year_of_min": float(np.argmin(pop)),
        "fail_phase": float(fail_phase),
        "ys_settled": _median(bys[-SETTLE_WIN:]) if bys.size else float("nan"),
        "ys_late": _median(ys[n // 2:]),
        "town_share_mean": _mean(town_share),
        "marr_age_mean": _mean(rec["marr_age"]),
        "celib_mean": _mean(rec["celib_share"]),
        "landless_mean": _mean(rec["landless_share"]),
        "wage_basket_trend": (wb1 / wb0) if (np.isfinite(wb0) and wb0 > 0) else float("nan"),
        "spoil_mean": _mean(rec["spoil_share"]),
        "export_mean": _mean(rec["export_share"]),
        "output_pc_mean": _mean(rec["output_pc"]),
        "arable_mean": _mean(rec["arable_share"]),
        "dues_mean": _mean(rec["dues_share"]),
        "town_income_gap_mean": _mean(rec["town_income_gap"]),
        "ledger_max": ledger_max,
        # ---- flags / counters
        "years_run": float(n),
        "aborted": float(n < years),     # model's own early stop (pop < floor*abort_floor*pop0)
        "burn_years": float(bpop.size),
        "missed_mean": _mean(rec["missed"]),
        "withholds_total": float(np.nansum(rec["withholds"])),
        "flights_total": float(np.nansum(rec["flights"])),
        "colonised_total": float(np.nansum(rec["colonised"])),
        "plague_events": float(sum(1 for e in m.events if e[1] in ("pandemic", "plague"))),
        "wage_basket_zero_start": float(not (np.isfinite(wb0) and wb0 > 0)),
    }
    for k, v in series.items():
        out[f"nan_years_{k}"] = float(np.size(v) - np.isfinite(np.asarray(v, float)).sum())
    return out


def run(params: dict) -> dict:
    cfg = build_config(dict(params))
    m = Model(cfg)
    m.run()
    return summarise(m, cfg.years)
