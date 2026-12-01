"""Unfiltered prior draws with the plague off (same harness as viability_window.py). argv: outname draw_seed n_draws."""
import pathlib, pickle, sys, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.register import build_stage1a  # noqa: E402
from terra2.experiments import sample_draw, jobs_for, run_jobs  # noqa: E402
OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
name, dseed, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = build_stage1a(); rng = np.random.default_rng(dseed)
draws = [sample_draw(R, rng) for _ in range(n)]
t = time.time()
res = {"prior": run_jobs(jobs_for(draws, "a", "en", 600, 1000, plague=False)),
       "centre": run_jobs(jobs_for([{}] * 10, "a", "en", 600, 1000, plague=False)), "draws": draws}
pickle.dump(res, (OUT / f"{name}.pkl").open("wb")); print("done", round(time.time() - t), flush=True)
