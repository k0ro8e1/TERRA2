"""refill-fix: can the region refill its own vacancies? Famine slope 0.25 (the look-1 value), arm (a), English corner."""
import pathlib, pickle, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import scripts.run_confirmatory as RC  # noqa: E402
from terra2.experiments import jobs_for, run_jobs  # noqa: E402

MODES = {"uncap": dict(refill_uncap=True), "bid": dict(refill_bid=True), "both": dict(refill_uncap=True, refill_bid=True)}
out, t = {}, time.time()
for name in sys.argv[1:]:
    kw = MODES[name]
    out[("prior", name)] = run_jobs(jobs_for([{**d, "famine_slope": 0.25} for d in RC.DRAWS], "a", "en", RC.YEARS, RC.N_HH, **kw), procs=1)
    out[("centre", name)] = run_jobs(jobs_for([{"famine_slope": 0.25}] * 10, "a", "en", RC.YEARS, RC.N_HH, **kw), procs=1)
    print(name, round(time.time() - t), flush=True)
pickle.dump(out, (RC.OUT / f"refill_{'_'.join(sys.argv[1:])}.pkl").open("wb"))
