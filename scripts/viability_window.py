"""viability-window sweep: unfiltered prior draws; two-part viability; settled yield:seed.

usage: viability_window.py OUT.pkl [--slice I K] [--no-plague] [--no-centre]
  --slice I K   run only draws I, I+K, I+2K, ... (seeds keep their draw index, so slices merge exactly)
  --no-plague   plague off (viability without the plague)
"""
import argparse, pathlib, pickle, sys, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.register import build_stage1a  # noqa: E402
from terra2.experiments import sample_draw, run_jobs  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
N_DRAWS, DRAW_SEED = 300, 20261130
ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--slice", nargs=2, type=int, default=(0, 1))
ap.add_argument("--no-plague", action="store_true")
ap.add_argument("--no-centre", action="store_true")
a = ap.parse_args()
R = build_stage1a()
rng = np.random.default_rng(DRAW_SEED)
draws = [sample_draw(R, rng) for _ in range(N_DRAWS)]
i0, k = a.slice
extra = {"plague": False} if a.no_plague else {}
base = dict(arm="a", corner="en", years=600, n_hh=1000, **extra)
idx = list(range(i0, N_DRAWS, k))
t = time.time()
res = {"prior": run_jobs([dict(base, seed=i, overrides=dict(draws[i])) for i in idx]),
       "centre": [] if a.no_centre else run_jobs([dict(base, seed=s, overrides={}) for s in range(i0, 10, k)]),
       "draws": draws, "idx": idx}
pickle.dump(res, (OUT / a.out).open("wb"))
print("done", round(time.time() - t), flush=True)
