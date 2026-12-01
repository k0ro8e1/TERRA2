"""Checks for sweep-noplague/model.py. Prints PASS/FAIL per check; exit code 1 if any FAIL."""
import json
import math
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/claude/terra2")

import numpy as np

import model as M
from terra2.model import Model, Config
from terra2.experiments import sample_draw

TOL = 1e-9


def finite(out):
    return all(isinstance(v, float) and math.isfinite(v) for v in out.values())


def nonfinite_keys(out):
    return [k for k, v in out.items() if not (isinstance(v, float) and math.isfinite(v))]


def timed_run(p):
    t = time.time()
    out = M.run(p)
    return out, time.time() - t


def direct_summary(_):
    """Same centre config built by hand, straight through Model (not through run())."""
    cfg = Config(arm="a", corner="en", n_hh=1000, years=400, seed=0, plague=False,
                 overrides=dict(M.CENTRE))
    m = Model(cfg)
    m.run()
    pop = np.asarray(m.rec["pop"], float)
    b = np.asarray(m.burn["pop"], float)
    return {"burn_min_rel": b.min() / m.pop_start, "run_min_rel": pop.min() / m.pop0,
            "final_rel": pop[-1] / m.pop0, "t0_rel": m.pop0 / m.pop_start,
            "year_of_min": float(np.argmin(pop)), "years_run": float(pop.size),
            "ledger_max": float(max(m.ledger_res.values())),
            "pop_sum": float(pop.sum()), "pop_mean": float(pop.mean())}


def main():
    results = {}
    base = M.baseline()

    # -- 0: wrapper hygiene (no model runs)
    ok0 = True
    try:
        M.build_config({"not_a_param": 1.0})
        ok0 = False
    except ValueError:
        pass
    c = M.build_config({"villein_large": 0.8, "villein_mid": 0.6, "a1": 2.0})
    s = c.overrides["villein_large"] + c.overrides["villein_mid"]
    ok0 &= abs(s - 1.0) < 1e-12 and abs(c.overrides["villein_large"] / c.overrides["villein_mid"] - 0.8 / 0.6) < 1e-12
    ok0 &= set(c.overrides) == set(M.FACTORS) and c.plague is False and c.arm == "a" and c.corner == "en"
    results["0_wrapper_hygiene"] = ok0
    print(f"[{'PASS' if ok0 else 'FAIL'}] 0 wrapper hygiene: unknown keys rejected, _consistency applied, "
          f"{len(M.FACTORS)} fr/ev factors passed as overrides")

    # draws for check 2 (sample_draw = uniform over register ranges, lo floored at 0, _consistency applied)
    rng = np.random.default_rng(1)
    draws = []
    for _ in range(8):
        d = sample_draw(M._R, rng)
        d.update(seed=0, years=200, n_hh=1000, plague=False)
        draws.append(d)
    p800 = dict(base, years=800)

    with Pool(2) as pool:
        t_all = time.time()
        a_centre = pool.apply_async(timed_run, (base,))
        a_direct = pool.apply_async(direct_summary, (None,))
        a_800 = pool.apply_async(timed_run, (p800,))
        a_draws = pool.map_async(timed_run, draws)
        centre, t_centre = a_centre.get()
        direct = a_direct.get()
        out800, t_800 = a_800.get()
        drawn = a_draws.get()
        wall = time.time() - t_all

    # -- 1: centre
    ok1 = finite(centre) and centre["ledger_max"] <= TOL
    results["1_centre"] = ok1
    print(f"[{'PASS' if ok1 else 'FAIL'}] 1 centre (seed 0, 400y): runs, ledger_max={centre['ledger_max']:.2e}, "
          f"outputs finite={finite(centre)} {nonfinite_keys(centre) or ''}")
    print(f"      viable={centre['viable']:.0f} min_rel={centre['min_rel']:.4f} burn_min_rel={centre['burn_min_rel']:.4f} "
          f"run_min_rel={centre['run_min_rel']:.4f} final_rel={centre['final_rel']:.4f} t0_rel={centre['t0_rel']:.4f} "
          f"ys_settled={centre['ys_settled']:.3f} ys_late={centre['ys_late']:.3f}")
    print(f"      time per run (400y + 50y burn-in, n_hh 1000, while sharing 2 cores): {t_centre:.1f}s")

    # -- 2: random draws
    bad = [(i, nonfinite_keys(o)) for i, (o, _) in enumerate(drawn) if not finite(o)]
    ok2 = not bad
    results["2_draws_finite"] = ok2
    vs = [o["viable"] for o, _ in drawn]
    print(f"[{'PASS' if ok2 else 'FAIL'}] 2 eight prior draws (rng seed 1, 200y): no NaN/inf"
          f"{'' if ok2 else ' -- bad: ' + str(bad)}; viable {int(sum(vs))}/8; "
          f"min_rel {[round(o['min_rel'], 3) for o, _ in drawn]}; mean time {np.mean([t for _, t in drawn]):.1f}s")

    # -- 3: horizon
    flip = out800["viable"] != centre["viable"]
    results["3_horizon"] = True   # report check: passes if it runs; the flip is reported, not failed
    print(f"[PASS] 3 horizon 800 vs 400 (report): viable {centre['viable']:.0f} -> {out800['viable']:.0f} "
          f"({'FLIPS' if flip else 'no flip'}); min_rel {centre['min_rel']:.4f} -> {out800['min_rel']:.4f}; "
          f"year_of_min(800)={out800['year_of_min']:.0f}; 800y run time {t_800:.1f}s; finite={finite(out800)}")
    results["3_flip"] = bool(flip)

    # -- 4: fidelity
    worst = 0.0
    for k, v in direct.items():
        w = centre[k] if k in centre else None
        if w is None:
            continue
        worst = max(worst, abs(w - v) / max(abs(v), 1e-300))
    ok4 = worst <= TOL
    results["4_fidelity"] = ok4
    print(f"[{'PASS' if ok4 else 'FAIL'}] 4 wrapper fidelity: run() vs direct Model, worst relative diff "
          f"{worst:.1e} over {sorted(k for k in direct if k in centre)}")
    print(f"      wall time for all model runs: {wall:.1f}s")

    results["timing_centre_s"] = t_centre
    results["baseline"] = {k: centre[k] for k in ("viable", "min_rel", "burn_min_rel", "run_min_rel", "final_rel")}
    with open(os.path.join(HERE, "notes", "check_results.json"), "w") as f:
        json.dump(results, f, indent=1)
    allok = all(results[k] for k in ("0_wrapper_hygiene", "1_centre", "2_draws_finite", "3_horizon", "4_fidelity"))
    print("ALL PASS" if allok else "SOME CHECKS FAILED")
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
