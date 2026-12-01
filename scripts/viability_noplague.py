"""Viability with the plague switched off: same unfiltered prior draws as the viability-window sweeps."""
import pathlib, pickle, sys, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.register import build_stage1a  # noqa: E402
from terra2.experiments import sample_draw, jobs_for, run_jobs  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
N_DRAWS, DRAW_SEED = 300, 20261130
R = build_stage1a()
rng = np.random.default_rng(DRAW_SEED)
draws = [sample_draw(R, rng) for _ in range(N_DRAWS)]
t = time.time()
res = {"prior": run_jobs(jobs_for(draws, "a", "en", 600, 1000, plague=False)),
       "centre": run_jobs(jobs_for([{}] * 10, "a", "en", 600, 1000, plague=False))}
res["draws"] = draws
pickle.dump(res, (OUT / "vw_noplague.pkl").open("wb"))
print("done", round(time.time() - t), flush=True)
