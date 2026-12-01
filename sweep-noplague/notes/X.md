# Stage X: artefact checks on the viability verdict (plague off)

**Built:** no variant. I took the first 24 LHS draws from specs/X.json (seed 303) and ran each one five ways: (a) the default, (b) T=800, (c) N=2000, (d) seed 1, (e) seed 2. That makes 120 runs (runs/X/manifest.jsonl), all finished with 0 errors and nothing in missing.jsonl. The analysis is in analysis/X/compare.py, compare.md and compare.csv.

**Viable share:** (a) 21/24 (0.875). (b) 21/24, (c) 21/24, (d) 23/24, (e) 21/24. Pooled over the three seeds it is 65/72 (0.90).

| check vs (a) | agreement | flips (viable to fail / fail to viable) | corr min_rel | median abs diff |
|---|---|---|---|---|
| T=800 | 1.00 | 0 / 0 | 0.998 | 0.000 |
| N=2000 | 1.00 | 0 / 0 | 0.973 | 0.045 |
| seed 1 | 0.92 | 0 / 2 | 0.888 | 0.077 |
| seed 2 | 1.00 | 0 / 0 | 0.929 | 0.047 |

**Horizon:** none of the 21 draws viable at 400 years fails between years 400 and 800. The first 400 years follow an identical path in both runs. In 9 of 24 draws the population minimum comes after year 400, but at a harmless level. One draw (18) drops to a run-phase minimum of 0.156 at year 760, but its burn-in had already made it non-viable. Two of the three failures are burn-in failures (15, 18), and the horizon cannot change those.

**Seed noise:** the seeds disagree on 2 of 24 draws (15 and 18). Both have a borderline burn-in minimum of 0.13 to 0.19, and in one run draw 18 lands exactly on 0.200. Seed noise explains about 5% of the variance in min_rel. N=2000 and T=800 add no disagreement beyond seed noise.

**Verdict:** 400 years, N=1000 and a single seed are adequate for the viability share. Single-seed verdicts are unreliable only for draws with min_rel between 0.13 and 0.20, and the share can move by about ±0.05.
