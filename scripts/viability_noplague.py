"""Same 300 prior draws (seed 20261130) and centre runs as the viability-window sweeps, with plague off."""
import pathlib, pickle, sys, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.register import build_stage1a  # noqa: E402
from terra2.experiments import sample_draw, jobs_for, run_jobs  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
R = build_stage1a()
rng = np.random.default_rng(20261130)
draws = [sample_draw(R, rng) for _ in range(300)]
t = time.time()
res = {"prior": run_jobs(jobs_for(draws, "a", "en", 600, 1000, plague=False)),
       "centre": run_jobs(jobs_for([{}] * 10, "a", "en", 600, 1000, plague=False)), "draws": draws}
pickle.dump(res, (OUT / "vw_noplague.pkl").open("wb"))
print("done", round(time.time() - t), flush=True)
