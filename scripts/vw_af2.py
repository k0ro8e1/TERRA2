"""D-25 check on the 600 saved no-plague draws (paired with vw_d23_np), run as two halves of 300, one process per
core. argv: out_name start end centre_seed_start"""
import pathlib, pickle, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.experiments import jobs_for, run_jobs  # noqa: E402
OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
name, a, b, c0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
draws = pickle.load((OUT / "vw_d23_np.pkl").open("rb"))["draws"]
jobs = jobs_for(draws, "a", "en", 600, 1000, plague=False)[a:b]          # seeds as in vw_d23_np (seed = draw index)
cjobs = jobs_for([{}] * 10, "a", "en", 600, 1000, plague=False)[c0:c0 + 5]
t = time.time()
res = {"prior": run_jobs(jobs, procs=1), "centre": run_jobs(cjobs, procs=1), "draws": draws[a:b], "start": a}
pickle.dump(res, (OUT / f"{name}.pkl").open("wb")); print("done", round(time.time() - t), flush=True)
