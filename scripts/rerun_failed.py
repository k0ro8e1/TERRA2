"""Rerun the failed jobs of a sweep pickle and merge them back in."""
import pathlib, pickle, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.experiments import run_jobs  # noqa: E402
RES = pathlib.Path(__file__).resolve().parents[1] / "results"
f = RES / sys.argv[1]
D = pickle.load(f.open("rb"))
for key in ("prior", "centre"):
    bad = [i for i, r in enumerate(D[key]) if not r.get("ok")]
    if bad:
        new = run_jobs([D[key][i]["job"] for i in bad])
        for i, r in zip(bad, new):
            D[key][i] = r
pickle.dump(D, f.open("wb"))
print("rerun", sum(1 for k in ("prior", "centre") for r in D[k] if r.get("ok")), "ok")
