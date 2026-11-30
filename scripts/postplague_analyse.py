import pathlib, pickle, sys
import numpy as np
RES = pathlib.Path(__file__).resolve().parents[1] / "results"
NAME = sys.argv[1] if len(sys.argv) > 1 else "postplague_diag"
out = pickle.load((RES / f"{NAME}.pkl").open("rb"))
keys = ["pop", "births", "d_base", "d_famine", "d_plague", "form_niche", "form_wage", "form_celib", "niche_avail",
        "wage_opp", "landless_pers", "hh_hiring_out", "pers_in_wage_hh", "wage_inc_share", "wage_real",
        "rent_acre_comp", "rent_acre_all", "auction_rent", "auction_bidders", "vacant_share", "neg_share", "acres_per_holder",
        "acres_per_person", "hungry_holders", "hungry_landless", "output_pc", "consumed_pc", "stocks", "debt", "marr_age"]
per = ("births", "d_base", "d_famine", "d_plague", "form_niche", "form_wage", "form_celib")
lines = []
P = lines.append
for kind in ("prior", "centre"):
    W = {"pre (20 yr before)": [], "+1–20": [], "+21–60": [], "+61–150": [], "+151–300": []}
    ev_stats = []
    for o in [o for o in out if o["kind"] == kind]:
        ev = o["events"]
        pand = [e for e in ev if e[1] == "pandemic"]
        if not pand:
            continue
        t = pand[0][0]
        rows = o["rows"]
        n = len(rows)
        after = [e for e in ev if e[0] > t]
        ev_stats.append((len(pand), len(after), np.mean([e[2] for e in after]) if after else 0.0,
                         len([e for e in ev if e[0] > t + 150]), n))
        for lab, (a, b) in zip(W, [(-20, 0), (1, 21), (21, 61), (61, 151), (151, 301)]):
            seg = rows[max(t + a, 0): min(t + b, n)]
            if not seg:
                continue
            d = {}
            for k in keys:
                v = np.array([r[k] for r in seg], float)
                if k in per:
                    v = v / np.maximum(np.array([r["pop"] for r in seg]), 1) * 1000
                d[k] = np.nanmean(v)
            d["pop"] = d["pop"] / o["pop0"]
            W[lab].append(d)
    P(f"## {kind}: {len(ev_stats)} runs with a pandemic")
    es = np.array(ev_stats)
    if es.size:
        P(f"pandemics per run {es[:,0].mean():.1f}; later outbreaks per run {es[:,1].mean():.0f} (mean mortality {es[:,2].mean():.3f}); "
          f"outbreaks more than 150 yr after the first pandemic {es[:,3].mean():.0f}")
    P("| measure (per 1,000 persons for flows) | " + " | ".join(W) + " |")
    P("|---" * (len(W) + 1) + "|")
    for k in keys:
        vals = [np.nanmedian([d[k] for d in W[w]]) if W[w] else np.nan for w in W]
        P(f"| {k} | " + " | ".join(f"{v:.3g}" for v in vals) + " |")
    P("")
(RES / f"{NAME}.md").write_text("\n".join(lines))
print("\n".join(lines))
