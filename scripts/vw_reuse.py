"""Rerun saved prior draws (paired comparison) on the current branch. argv: out_name src_pkl [src_pkl ...] [--plague]
Parameters new since the source draws are drawn from their prior with a fixed separate seed."""
import pathlib, pickle, sys, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.register import build_stage1a, FR, EV  # noqa: E402
from terra2.experiments import jobs_for, run_jobs  # noqa: E402
OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
plague = "--plague" in sys.argv
name, srcs = args[0], args[1:]
draws = []
for s in srcs:
    draws += pickle.load((OUT / f"{s}.pkl").open("rb"))["draws"]
R = build_stage1a(); rng = np.random.default_rng(2026122)
new = [p for p in R.select("core") if p.cls in (FR, EV) and p.lo is not None and p.name not in draws[0]]
for d in draws:
    for p in new:
        d[p.name] = float(rng.uniform(p.lo, p.hi))
print("new params drawn:", [p.name for p in new], flush=True)
t = time.time()
res = {"prior": run_jobs(jobs_for(draws, "a", "en", 600, 1000, plague=plague)),
       "centre": run_jobs(jobs_for([{}] * 10, "a", "en", 600, 1000, plague=plague)), "draws": draws}
pickle.dump(res, (OUT / f"{name}.pkl").open("wb")); print("done", round(time.time() - t), flush=True)
