"""Reduced confirmatory run of Stage 1a (D-2). Resumable: each experiment block is saved to results/ as it ends.

    python scripts/run_confirmatory.py [block ...]

Blocks: arms, nulls, mediator, widths, soil, fullN, struct, sobol. With no arguments, runs every block not yet
saved. The draws (and seeds) are fixed by DRAW_SEED, so every block is paired with every other.
"""
from __future__ import annotations

import pathlib
import pickle
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.register import build_stage1a  # noqa: E402
from terra2.experiments import sample_draw, jobs_for, run_jobs  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(exist_ok=True)
DRAW_SEED = 20261128
N_INIT = 50          # D-2 (spec: 200)
N_HH = 1000          # D-2 (spec: 2,000); full-N check subset below
N_FULL_CHECK = 20
YEARS, YEARS_LONG = 600, 1200
SOBOL_BASE, SOBOL_SEEDS = 32, 3
STRUCT_DRAWS = 10
STRUCT_SET = ("chi_star", "r_pc", "r0", "w_star", "H_her", "h_arb", "K_bid", "w_max", "dues_step", "custom_lag")

R = build_stage1a()
_rng = np.random.default_rng(DRAW_SEED)
DRAWS = [sample_draw(R, _rng) for _ in range(N_INIT)]
_rng = np.random.default_rng(DRAW_SEED + 1)
DRAWS_W05 = [sample_draw(R, _rng, width=0.5) for _ in range(N_INIT)]
_rng = np.random.default_rng(DRAW_SEED + 2)
DRAWS_W2 = [sample_draw(R, _rng, width=2.0) for _ in range(N_INIT)]


def blocks():
    B = {}
    B["arms"] = {(a, c): jobs_for(DRAWS, a, c, YEARS, N_HH) for a in ("L", "a", "d", "ad") for c in ("en", "fr")}
    B["nulls"] = {(k, "en"): jobs_for(DRAWS, "a", "en", YEARS, N_HH, null=k) for k in ("N1", "N1b", "N2")}
    B["mediator"] = {("kmin", "en"): jobs_for(DRAWS, "a", "en", YEARS, N_HH, kappa_min=True),
                     ("kmin_fs", "en"): jobs_for(DRAWS, "a", "en", YEARS, N_HH, kappa_min=True, freeze_sigma=True),
                     ("kmin_fp", "en"): jobs_for(DRAWS, "a", "en", YEARS, N_HH, kappa_min=True, freeze_pc=True)}
    B["widths"] = {("a_w05", c): jobs_for(DRAWS_W05, "a", c, YEARS, N_HH) for c in ("en", "fr")}
    B["widths"].update({("a_w2", c): jobs_for(DRAWS_W2, "a", c, YEARS, N_HH) for c in ("en", "fr")})
    B["soil"] = {("a_1200", "en"): jobs_for(DRAWS, "a", "en", YEARS_LONG, N_HH),
                 ("a_frozen", "en"): jobs_for(DRAWS, "a", "en", YEARS_LONG, N_HH, soil_frozen=True),
                 ("L_1200", "en"): jobs_for(DRAWS, "L", "en", YEARS_LONG, N_HH),
                 ("L_frozen", "en"): jobs_for(DRAWS, "L", "en", YEARS_LONG, N_HH, soil_frozen=True),
                 ("noplague_1200", "en"): jobs_for(DRAWS, "a", "en", YEARS_LONG, N_HH, plague=False)}
    B["fullN"] = {(a + "_N2000", "en"): jobs_for(DRAWS[:N_FULL_CHECK], a, "en", YEARS, 2 * N_HH) for a in ("a", "L")}
    st = {}
    for name in STRUCT_SET:
        v = R[name]
        for tag, f in (("lo", 0.5), ("hi", 1.0 + 0.5)):
            jobs = jobs_for(DRAWS[:STRUCT_DRAWS], "a", "en", YEARS, N_HH)
            for j in jobs:
                j["overrides"] = {**j["overrides"], name: v * f}
            st[(f"struct_{name}_{tag}", "en")] = jobs
    B["struct"] = st
    B["sobol"] = sobol_jobs()
    return B


GROUPS = {"route_kappa": ("a0", "a1", "a2", "a3", "theta_chi", "theta_rev"),
          "power": ("S_v0", "g_s", "delta_s", "C_l", "beta_b", "c_C"),
          "random": ("lambda_p", "c_e", "p_u", "r_risk", "theta_o", "f0")}


def sobol_jobs():
    """Grouped Jansen design (D-2: base N 32, 3 seeds): matrices A, B and one A_B^(g) per group."""
    rng = np.random.default_rng(DRAW_SEED + 3)
    names = sorted(set(sum(GROUPS.values(), ())))
    A = [sample_draw(R, rng, only=names) for _ in range(SOBOL_BASE)]
    B = [sample_draw(R, rng, only=names) for _ in range(SOBOL_BASE)]
    out = {}
    for tag, mats in (("A", A), ("B", B)):
        out[("sobol_" + tag, "en")] = [dict(arm="a", corner="en", years=YEARS, n_hh=N_HH, seed=1000 * s + i,
                                            overrides=dict(d)) for i, d in enumerate(mats) for s in range(SOBOL_SEEDS)]
    for g, members in GROUPS.items():
        mix = [{**a, **{k: b[k] for k in members}} for a, b in zip(A, B)]
        out[("sobol_AB_" + g, "en")] = [dict(arm="a", corner="en", years=YEARS, n_hh=N_HH, seed=1000 * s + i,
                                             overrides=dict(d)) for i, d in enumerate(mix) for s in range(SOBOL_SEEDS)]
    return out


def main(which):
    B = blocks()
    for name in which or list(B):
        f = OUT / f"{name}.pkl"
        if f.exists() and not which:
            print("skip", name)
            continue
        t = time.time()
        res = {k: run_jobs(v) for k, v in B[name].items()}
        pickle.dump(res, f.open("wb"))
        print(name, sum(len(v) for v in res.values()), "runs", round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
