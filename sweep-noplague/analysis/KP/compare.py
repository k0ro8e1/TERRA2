"""Paired knockout comparison across the 40 KP draws -> analysis/KP/compare.md (+ compare.csv)."""
import json, os, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
res = {}
n_err = 0
for line in open(os.path.join(ROOT, "runs", "KP", "results.jsonl")):
    r = json.loads(line)
    if r.get("error"):
        n_err += 1
        continue
    m = r["meta"]
    ko = m["knockout"][0] if m["knockout"] else "intact"
    res[(m["draw"], ko)] = r["outputs"]
draws = sorted({d for d, _ in res})
kos = ["no_town", "no_open_economy", "no_demand_extraction", "no_land_use", "no_credit", "no_lord_spend"]

def v(o): return int(o["viable"] >= 0.5)

intact = {d: res[(d, "intact")] for d in draws if (d, "intact") in res}
lines = ["# KP paired knockout comparison (40 LHS draws, seed 404, plague off)", "",
         f"Runs ok: {len(res)}, errors: {n_err}. Intact draws: {len(intact)}; "
         f"intact viable: {sum(v(o) for o in intact.values())}/{len(intact)}.", "",
         "| knockout | pairs | viable intact | viable KO | V->NV | NV->V | median d min_rel | median d (intact-viable) | median d (intact-NV) | KO lower min_rel |",
         "|---|---|---|---|---|---|---|---|---|---|"]
csv = ["knockout,pairs,viable_intact,viable_ko,v_to_nv,nv_to_v,med_d_minrel,med_d_viable,med_d_nonviable,share_lower"]
detail = []
for ko in kos:
    ps = [(intact[d], res[(d, ko)], d) for d in intact if (d, ko) in res]
    n = len(ps)
    vi = sum(v(a) for a, _, _ in ps); vk = sum(v(b) for _, b, _ in ps)
    v2n = [d for a, b, d in ps if v(a) and not v(b)]
    n2v = [d for a, b, d in ps if not v(a) and v(b)]
    dd = [b["min_rel"] - a["min_rel"] for a, b, _ in ps]
    ddv = [b["min_rel"] - a["min_rel"] for a, b, _ in ps if v(a)]
    ddn = [b["min_rel"] - a["min_rel"] for a, b, _ in ps if not v(a)]
    med = lambda x: st.median(x) if x else float("nan")
    lower = sum(1 for x in dd if x < 0)
    lines.append(f"| {ko} | {n} | {vi} | {vk} | {len(v2n)} | {len(n2v)} | {med(dd):+.4f} | {med(ddv):+.4f} | {med(ddn):+.4f} | {lower}/{n} |")
    csv.append(f"{ko},{n},{vi},{vk},{len(v2n)},{len(n2v)},{med(dd):.5f},{med(ddv):.5f},{med(ddn):.5f},{lower/n if n else 0:.3f}")
    detail.append(f"- **{ko}**: V->NV draws {v2n}; NV->V draws {n2v}")
lines += ["", "## Flipping draws", ""] + detail
# town focus
ps = [(d, intact[d], res[(d, "no_town")]) for d in intact if (d, "no_town") in res]
nv = [(d, a, b) for d, a, b in ps if not v(a)]
lines += ["", "## Town knockout and non-viable draws", "",
          f"Intact non-viable draws: {len(nv)}; rescued by no_town: {sum(v(b) for _, _, b in nv)}.",
          "", "| draw | min_rel intact | min_rel no_town | fail_phase intact | fail_phase no_town | town_share intact |", "|---|---|---|---|---|---|"]
for d, a, b in nv:
    lines.append(f"| {d} | {a['min_rel']:.3f} | {b['min_rel']:.3f} | {a.get('fail_phase')} | {b.get('fail_phase')} | {a.get('town_share_mean', float('nan')):.3f} |")
# failure phase of intact non-viables
lines += ["", "Intact fail_phase counts: " + json.dumps(
    {str(k): sum(1 for o in intact.values() if not v(o) and o.get("fail_phase") == k)
     for k in {o.get("fail_phase") for o in intact.values() if not v(o)}})]
open(os.path.join(HERE, "compare.md"), "w").write("\n".join(lines) + "\n")
open(os.path.join(HERE, "compare.csv"), "w").write("\n".join(csv) + "\n")
print("wrote compare.md")
