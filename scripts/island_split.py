"""Split the migration valve (branch island-split): emigration only or immigration only, one mode per process."""
import pathlib, pickle, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import scripts.run_confirmatory as RC  # noqa: E402
from terra2.experiments import jobs_for, run_jobs  # noqa: E402

mode = sys.argv[1]
out, t = {}, time.time()
for sl in (0.05, 0.125, 0.25):
    kw = dict(migration_valve=True, migration_mode=mode)
    out[("prior", sl, mode)] = run_jobs(jobs_for([{**d, "famine_slope": sl} for d in RC.DRAWS], "a", "en", RC.YEARS, RC.N_HH, **kw), procs=1)
    out[("centre", sl, mode)] = run_jobs(jobs_for([{"famine_slope": sl}] * 10, "a", "en", RC.YEARS, RC.N_HH, **kw), procs=1)
    print(sl, mode, round(time.time() - t), flush=True)
pickle.dump(out, (RC.OUT / f"island_{mode}.pkl").open("wb"))
