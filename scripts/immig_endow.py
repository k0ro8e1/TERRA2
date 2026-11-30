"""refill-fix: immigration-only with no grain endowment, on half of the look-1 draws (part = 0 or 1)."""
import pathlib, pickle, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import scripts.run_confirmatory as RC  # noqa: E402
from terra2.experiments import jobs_for, run_jobs  # noqa: E402
part = int(sys.argv[1])
jobs = jobs_for([{**d, "famine_slope": 0.25, "immig_endow": 0.0} for d in RC.DRAWS], "a", "en", RC.YEARS, RC.N_HH,
                migration_valve=True, migration_mode="in")[part::2]
cjobs = jobs_for([{"famine_slope": 0.25, "immig_endow": 0.0}] * 10, "a", "en", RC.YEARS, RC.N_HH,
                 migration_valve=True, migration_mode="in")[part::2]
pickle.dump({"prior": run_jobs(jobs, procs=1), "centre": run_jobs(cjobs, procs=1)},
            (RC.OUT / f"immig_noendow_{part}.pkl").open("wb"))
print("done", part)
