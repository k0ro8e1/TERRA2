"""Merge slice pickles from viability_window.py --slice into one pickle ordered by draw index."""
import pathlib, pickle, sys
RES = pathlib.Path(__file__).resolve().parents[1] / "results"
out, parts = sys.argv[1], sys.argv[2:]
prior, centre, draws = {}, [], None
for f in parts:
    d = pickle.load((RES / f).open("rb"))
    draws = d["draws"]
    for i, r in zip(d["idx"], d["prior"]):
        prior[i] = r
    centre += d["centre"]
pickle.dump({"prior": [prior[i] for i in sorted(prior)], "centre": centre, "draws": draws},
            (RES / out).open("wb"))
print("merged", len(prior), "prior,", len(centre), "centre")
