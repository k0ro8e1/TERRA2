"""Analyse the reduced confirmatory look (D-2) and write results/REPORT.md and results/standard_plot.png."""
from __future__ import annotations

import json
import pathlib
import pickle
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.register import build_stage1a, CONST  # noqa: E402
from terra2 import patterns as PT  # noqa: E402
from terra2 import observe as O  # noqa: E402

RES = pathlib.Path(__file__).resolve().parents[1] / "results"
R = build_stage1a()
p = type("P", (), {n: q.value for n, q in R.params.items()})
rng = np.random.default_rng(7)
NB = 1000


def load():
    D = {}
    for f in sorted(RES.glob("*.pkl")):
        D.update(pickle.load(f.open("rb")))
    return D


def fmt(x):
    if isinstance(x, float):
        return f"{x:.3f}"
    if isinstance(x, tuple):
        return "(" + ", ".join(fmt(v) for v in x) + ")"
    if isinstance(x, dict):
        return "{" + ", ".join(f"{k}: {fmt(v)}" for k, v in x.items()) + "}"
    return str(x)


def sobol(D):
    names = ("route_kappa", "power", "random")
    def y(key, outcome):
        rs = D.get((key, "en"), [])
        if not rs:
            return None
        n = len(rs) // max(1, CONST.get("sobol_seeds", 3))
        vals = [outcome(r) for r in rs]
        return np.array(vals, float)
    out = {}
    for label, f in (("takeoff", lambda r: float(r["class"]["takeoff"]) if r.get("ok") else 0.0),
                     ("final_mkt_land", lambda r: float(np.nanmean(r["mkt_land"][-50:])) if r.get("ok") else np.nan)):
        A, B = y("sobol_A", f), y("sobol_B", f)
        if A is None:
            continue
        V = np.nanvar(np.concatenate([A, B]))
        row = {}
        for g in names:
            ABg = y("sobol_AB_" + g, f)
            if V <= 0 or ABg is None:
                row[g] = {"S": np.nan, "ST": np.nan}
                continue
            S = 1.0 - np.nanmean((B - ABg) ** 2) / (2 * V)
            ST = np.nanmean((A - ABg) ** 2) / (2 * V)
            bs = []
            for _ in range(NB // 2):
                i = rng.integers(0, A.size, A.size)
                bs.append(np.nanmean((A[i] - ABg[i]) ** 2) / (2 * V))
            row[g] = {"S": float(S), "ST": float(ST), "ST_ci": tuple(np.percentile(bs, [CONST["ci_lo"], CONST["ci_hi"]]))}
        out[label] = {"V": float(V), **row}
    t = out.get("takeoff", {})
    ok = (t and np.isfinite(t["route_kappa"]["ST"]) and t["route_kappa"]["ST_ci"][0] > t["power"]["ST_ci"][1]
          and t["route_kappa"]["ST_ci"][0] > t["random"]["ST_ci"][1])
    return {**out, "pass": bool(ok), "inconclusive": (t.get("V", 0) == 0) if t else True}


def struct(D):
    base = [r for r in D[("a", "en")][:10]]
    def m(rs):
        return (np.mean([float(r["class"]["takeoff"]) for r in rs]),
                np.nanmean([np.nanmean(r["mkt_land"][-50:]) for r in rs if r.get("ok")]),
                np.mean([r["viable"] for r in rs]))
    b = m(base)
    rows, sens = {}, []
    for k, rs in D.items():
        if not k[0].startswith("struct_"):
            continue
        v = m(rs)
        rows[k[0]] = {"takeoff": v[0], "mkt_land": v[1], "viable": v[2]}
        if abs(v[0] - b[0]) > 0 or abs(v[1] - b[1]) > CONST["struct_sens"] or abs(v[2] - b[2]) > CONST["struct_sens"] * 2:
            sens.append(k[0].replace("struct_", "").rsplit("_", 1)[0])
    return {"base": {"takeoff": b[0], "mkt_land": b[1], "viable": b[2]}, "rows": rows, "sensitive": sorted(set(sens))}


def fullN(D):
    out = {}
    for arm in ("a", "L"):
        small = D[(arm, "en")][:20]
        big = D.get((arm + "_N2000", "en"), [])
        f = lambda rs: (np.mean([float(r["class"]["takeoff"]) for r in rs]),
                        np.nanmean([np.nanmean(r["mkt_land"][-50:]) for r in rs if r.get("ok")]),
                        np.mean([r["viable"] for r in rs]))
        out[arm] = {"N1000": f(small), "N2000": f(big) if big else None}
    return out


def viability(D):
    return {f"{k[0]}/{k[1]}": float(np.mean([r["viable"] for r in v])) for k, v in D.items()
            if k[0] in ("L", "a", "d", "ad", "a_1200", "noplague_1200", "L_1200")}


def landless_and_wages(D):
    out = {}
    for k in (("a", "en"), ("a", "fr"), ("L", "en")):
        rs = [r for r in D[k] if r.get("ok")]
        out[f"{k[0]}/{k[1]}"] = {
            "max_mkt_land": float(np.mean([np.nanmax(r["mkt_land"]) for r in rs])),
            "max_wage_share": float(np.mean([np.nanmax(r["wage_share"]) for r in rs])),
            "share_runs_land>=0.5": float(np.mean([np.nanmax(r["mkt_land"]) >= p.takeoff_land for r in rs])),
            "share_runs_wage>=0.25": float(np.mean([np.nanmax(r["wage_share"]) >= p.takeoff_wage for r in rs])),
            "mean_landless_share": float(np.mean([np.nanmean(r["landless_share"]) for r in rs])),
            "exits_per_run": float(np.mean([r["exits"].sum() for r in rs])),
            "bindings_per_run": float(np.mean([r["bindings"].sum() for r in rs])),
        }
    return out


def standard_plot(D):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rs = [r for r in D[("a", "en")] if r.get("ok") and r["viable"]] or [r for r in D[("a", "en")] if r.get("ok")]
    r = rs[0]
    t = np.arange(r["pop"].size)
    fig, ax = plt.subplots(5, 1, figsize=(9, 11), sharex=True)
    ax[0].plot(t, r["pg_nom"], label="grain (nominal)")
    ax[0].set_yscale("log"); ax[0].legend(); ax[0].set_ylabel("price, UA")
    ax[1].plot(t, r["wage_nom"], label="nominal wage")
    ax[1].plot(t, r["wage_real"], label="real wage (grain/day)")
    ax[1].set_yscale("log"); ax[1].legend()
    ax[2].plot(t, r["rent_wage"], label="rent/wage")
    ax[2].legend()
    ax[3].plot(t, r["output_pc"], label="output per head (bu)")
    ax[3].legend()
    ax[4].plot(t, r["pop"], label="population")
    ax[4].plot(t, r["mkt_land"] * r["pop"].max(), label="market-allocated land (scaled)")
    ax[4].legend(); ax[4].set_xlabel("year")
    for y, k, v in r["events"]:
        if k in ("pandemic", "enclosure"):
            for a in ax:
                a.axvline(y, color="k" if k == "pandemic" else "r", lw=0.6, alpha=0.6)
    fig.suptitle("TERRA2 Stage 1a, arm (a), English-type corner, draw 0 (black: pandemic)")
    fig.tight_layout()
    fig.savefig(RES / "standard_plot.png", dpi=110)


def main():
    D = load()
    out = {}
    have = lambda *ks: all(k in D for k in ks)
    if have(("a", "en"), ("L", "en"), ("N1", "en"), ("N1b", "en")):
        out["H1"] = PT.H1(D, rng, NB)
    if have(("ad", "en"), ("d", "en"), ("a", "en"), ("L", "en")):
        out["H2"] = PT.H2(D, rng, NB)
    if have(("kmin", "en")):
        out["H3"] = PT.H3(D, p)
    if have(("a", "fr"), ("a", "en")):
        out["H4"] = PT.H4(D, p)
    if have(("sobol_A", "en")):
        out["H5"] = sobol(D)
    if have(("a_1200", "en"), ("a_frozen", "en")):
        out["H6"] = PT.H6(D, rng, NB, p)
    if have(("N2", "en")):
        out["H7"] = PT.H7(D, rng, NB)
    out["H8"] = PT.H8(D)
    out["H9"] = PT.H9(D)
    out["H11"] = PT.H11(D, p)
    if have(("a_1200", "en")):
        out["F1P2"] = PT.F1P2(D)
    extra = {"viability": viability(D), "land_wage": landless_and_wages(D)}
    if any(k[0].startswith("struct_") for k in D):
        extra["struct"] = struct(D)
    if have(("a_N2000", "en")):
        extra["fullN"] = fullN(D)
    c = R.counts("core")
    sens = extra.get("struct", {}).get("sensitive", [])
    extra["effective_count"] = c["fr"] + c["ev_wide"] + len([s for s in sens if not R.get(s).defines_pattern])
    standard_plot(D)
    lines = ["# TERRA2 Stage 1a: reduced confirmatory look (D-2), results", "",
             f"Freeze hash and look log: `results/looks.json`. Runs: {sum(len(v) for v in D.values())}.", "",
             "| Pattern | Verdict | Key statistics |", "|---|---|---|"]
    for k, v in out.items():
        if k == "F1P2":
            continue
        verdict = "inconclusive" if v.get("inconclusive") else ("PASS" if v.get("pass") else "FAIL")
        stats = {kk: vv for kk, vv in v.items() if kk not in ("pass", "inconclusive")}
        lines.append(f"| {k} | **{verdict}** | {fmt(stats)} |")
    lines += ["", "## F1 / P-2 (calibration targets)", "", fmt(out.get("F1P2", {})), ""]
    for k, v in extra.items():
        lines += [f"## {k}", "", "```", json.dumps(v, indent=1, default=lambda o: float(o) if np.isscalar(o) else str(o)), "```", ""]
    (RES / "REPORT.md").write_text("\n".join(lines))
    print("\n".join(lines[:20]))


if __name__ == "__main__":
    main()
