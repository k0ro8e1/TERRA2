"""Celibacy measures over the first 100 run years for saved draws (plague off). argv: out_name src_pkl"""
import pathlib, pickle, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.experiments import jobs_for, run_jobs  # noqa: E402
OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
name, src = sys.argv[1], sys.argv[2]
draws = pickle.load((OUT / f"{src}.pkl").open("rb"))["draws"]
res = {"prior": run_jobs(jobs_for(draws, "a", "en", 100, 1000, plague=False)), "draws": draws}
pickle.dump(res, (OUT / f"{name}.pkl").open("wb")); print("done", flush=True)
