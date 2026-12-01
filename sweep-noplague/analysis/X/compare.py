"""Stage X artefact comparison: checks b (T=800), c (N=2000), d/e (seeds 1,2) vs a (default).
Reads runs/X/results/*.results.jsonl; writes analysis/X/compare.md and compare.csv."""
import json, glob, os, math, statistics as st

ROOT = "/home/claude/terra2/sweep-noplague"
rows = {}
errs = 0
for fn in glob.glob(f"{ROOT}/runs/X/results/*.results.jsonl"):
    for l in open(fn):
        d = json.loads(l)
        rid = d.get("run_id")
        out = d.get("outputs") or d.get("result") or {}
        if d.get("error") or not out:
            errs += 1
            continue
        _, c, i = rid.split("-")
        rows[(c, int(i))] = out

def corr(x, y):
    n = len(x)
    if n < 3: return float("nan")
    mx, my = sum(x)/n, sum(y)/n
    sx = math.sqrt(sum((a-mx)**2 for a in x)); sy = math.sqrt(sum((b-my)**2 for b in y))
    return sum((a-mx)*(b-my) for a, b in zip(x, y))/(sx*sy) if sx and sy else float("nan")

draws = sorted({i for (c, i) in rows if c == "a"})
L = ["# Stage X artefact checks (plague off)", "",
     f"Draws with (a) result: {len(draws)}; errored/missing rows: {errs}; total ok rows: {len(rows)}", ""]
va = {i: rows[("a", i)]["viable"] >= 0.5 for i in draws}
L.append(f"(a) default viable share: {sum(va.values())}/{len(draws)}")
L += ["", "| check | n | viable share (check) | viable share (a, same draws) | agreement | a-viable->check-fail | a-fail->check-viable | corr min_rel | median abs diff min_rel |",
      "|---|---|---|---|---|---|---|---|---|"]
names = {"b": "T=800", "c": "N=2000", "d": "seed 1", "e": "seed 2"}
csv = ["check,draw,viable_a,viable_chk,min_rel_a,min_rel_chk,year_of_min_chk,run_min_rel_chk"]
stats = {}
for c in "bcde":
    ids = [i for i in draws if (c, i) in rows]
    if not ids: continue
    vc = {i: rows[(c, i)]["viable"] >= 0.5 for i in ids}
    agree = sum(va[i] == vc[i] for i in ids)
    f_vf = sum(va[i] and not vc[i] for i in ids)
    f_fv = sum((not va[i]) and vc[i] for i in ids)
    xa = [rows[("a", i)]["min_rel"] for i in ids]; xc = [rows[(c, i)]["min_rel"] for i in ids]
    ok = [(a, b) for a, b in zip(xa, xc) if math.isfinite(a) and math.isfinite(b)]
    r = corr([a for a, _ in ok], [b for _, b in ok])
    mad = st.median([abs(a-b) for a, b in ok]) if ok else float("nan")
    stats[c] = dict(ids=ids, vc=vc, disagree=len(ids)-agree)
    L.append(f"| {c} {names[c]} | {len(ids)} | {sum(vc.values())}/{len(ids)} | {sum(va[i] for i in ids)}/{len(ids)} | "
             f"{agree/len(ids):.2f} | {f_vf} | {f_fv} | {r:.3f} | {mad:.3f} |")
    for i in ids:
        o = rows[(c, i)]; a = rows[("a", i)]
        csv.append(f"{c},{i},{int(va[i])},{int(vc[i])},{a['min_rel']:.4f},{o['min_rel']:.4f},{o.get('year_of_min')},{o.get('run_min_rel')}")

L += ["", "## Horizon (b): does 400 years understate failure?"]
if "b" in stats:
    ids = stats["b"]["ids"]
    late = [i for i in ids if va[i] and not stats["b"]["vc"][i] and rows[("b", i)]["year_of_min"] > 400]
    late_min = [i for i in ids if rows[("b", i)]["year_of_min"] > 400]
    same400 = [i for i in ids if abs(rows[("b", i)]["burn_min_rel"] - rows[("a", i)]["burn_min_rel"]) < 1e-9]
    L.append(f"- Viable at 400 but failing in years 400-800 (year_of_min > 400): {len(late)} of {sum(va[i] for i in ids)} viable-at-400 draws {late}")
    L.append(f"- Draws whose 800-year population minimum falls after year 400 (any verdict): {len(late_min)}/{len(ids)}")
    L.append(f"- Draws whose burn-in minimum is identical in (a) and (b) (same RNG path): {len(same400)}/{len(ids)}")
    other = [i for i in ids if va[i] != stats["b"]["vc"][i] and i not in late]
    L.append(f"- Other (b) flips (not explained by a late minimum): {other}")

L += ["", "## Which phase fails (a)"]
for i in draws:
    if not va[i]:
        o = rows[("a", i)]
        L.append(f"- draw {i}: burn_min_rel {o['burn_min_rel']:.3f}, run_min_rel {o['run_min_rel']:.3f}")
if "b" in stats:
    rf = [i for i in stats["b"]["ids"] if rows[("b", i)]["run_min_rel"] < 0.2 <= rows[("a", i)]["run_min_rel"]]
    L.append(f"- Draws whose run phase newly drops below 0.2 only in years 400-800: {rf} (verdict already non-viable via burn-in if listed above)")
L += ["", "## Seed noise (d, e)"]
seeds = [i for i in draws if ("d", i) in rows and ("e", i) in rows]
if seeds:
    split = [i for i in seeds if len({va[i], rows[("d", i)]["viable"] >= 0.5, rows[("e", i)]["viable"] >= 0.5}) > 1]
    L.append(f"- Draws whose verdict is not unanimous across seeds 0/1/2: {len(split)}/{len(seeds)} {split}")
    sd = [st.pstdev([rows[(k, i)]["min_rel"] for k in "ade"]) for i in seeds]
    allv = [rows[(k, i)]["min_rel"] for i in seeds for k in "ade"]
    L.append(f"- Median within-draw SD of min_rel across seeds: {st.median(sd):.3f}; total SD of min_rel across draws x seeds: {st.pstdev(allv):.3f}")
    # share of min_rel variance that is seed noise (within-draw) vs between draws
    within = st.mean([st.pvariance([rows[(k, i)]["min_rel"] for k in "ade"]) for i in seeds])
    L.append(f"- Within-draw (seed) share of min_rel variance: {within/st.pvariance(allv):.2f}")
    # seed-noise share of verdict disagreement: compare disagreement rates of b,c with seed-only rates
    seed_rate = st.mean([stats[k]["disagree"]/len(stats[k]["ids"]) for k in "de" if k in stats])
    L.append(f"- Mean seed-only disagreement rate (d,e vs a): {seed_rate:.2f}")
    for k in "bc":
        if k in stats:
            rk = stats[k]["disagree"]/len(stats[k]["ids"])
            if rk:
                L.append(f"- {names[k]} disagreement rate {rk:.2f}; share attributable to seed noise ~ {min(1.0, seed_rate/rk):.2f}")
            else:
                L.append(f"- {names[k]} disagreement rate 0.00 (below the seed-noise rate; nothing left to attribute)")
    L.append(f"- Pooled 3-seed viable share: {sum(rows[(k,i)]['viable']>=0.5 for i in seeds for k in 'ade')}/{3*len(seeds)}")

open(f"{ROOT}/analysis/X/compare.md", "w").write("\n".join(L) + "\n")
open(f"{ROOT}/analysis/X/compare.csv", "w").write("\n".join(csv) + "\n")
print("\n".join(L))
