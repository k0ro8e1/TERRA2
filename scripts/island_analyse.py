import pathlib, pickle, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
D = pickle.load(open(pathlib.Path(__file__).resolve().parents[1] / "results/island.pkl", "rb"))
rows = ["| Draws | Famine slope | Valve | Viable | Lowest pop / t0 (median) | Final pop / t0 (median) | Take-off | Runs land ≥ 0.5 | Runs wage ≥ 0.25 |",
        "|---|---|---|---|---|---|---|---|---|"]
for (kind, sl, vn), rs in D.items():
    rs = [r for r in rs if r.get("ok") and r["pop0"] > 0]
    mn = np.median([r["pop"].min() / r["pop0"] for r in rs])
    fin = np.median([r["pop"][-1] / r["pop0"] for r in rs])
    rows.append(f"| {kind} | {sl} | {vn} | {np.mean([r['viable'] for r in rs]):.2f} | {mn:.2f} | {fin:.2f} | "
                f"{np.mean([r['class']['takeoff'] for r in rs]):.2f} | {np.mean([np.nanmax(r['mkt_land']) >= 0.5 for r in rs]):.2f} | "
                f"{np.mean([np.nanmax(r['wage_share']) >= 0.25 for r in rs]):.2f} |")
print("\n".join(rows))
