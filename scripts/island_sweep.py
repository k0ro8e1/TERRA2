"""Island-effect check (branch island-valves): famine slope × trade/migration valves, on the look-1 draws."""
import pathlib, pickle, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import scripts.run_confirmatory as RC  # noqa: E402  (same draws and seeds as look 1)
from terra2.experiments import jobs_for, run_jobs  # noqa: E402

SLOPES = (0.05, 0.125, 0.25)
VALVES = {"none": {}, "trade": {"trade_valve": True}, "migration": {"migration_valve": True},
          "both": {"trade_valve": True, "migration_valve": True}}
out = {}
t = time.time()
for sl in SLOPES:
    for vn, vk in VALVES.items():
        draws = [{**d, "famine_slope": sl} for d in RC.DRAWS]
        out[("prior", sl, vn)] = run_jobs(jobs_for(draws, "a", "en", RC.YEARS, RC.N_HH, **vk))
        out[("centre", sl, vn)] = run_jobs(jobs_for([{"famine_slope": sl}] * 10, "a", "en", RC.YEARS, RC.N_HH, **vk))
        print(sl, vn, round(time.time() - t), flush=True)
pickle.dump(out, (RC.OUT / "island.pkl").open("wb"))
