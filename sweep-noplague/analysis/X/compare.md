# Stage X artefact checks (plague off)

Draws with (a) result: 24; errored/missing rows: 0; total ok rows: 120

(a) default viable share: 21/24

| check | n | viable share (check) | viable share (a, same draws) | agreement | a-viable->check-fail | a-fail->check-viable | corr min_rel | median abs diff min_rel |
|---|---|---|---|---|---|---|---|---|
| b T=800 | 24 | 21/24 | 21/24 | 1.00 | 0 | 0 | 0.998 | 0.000 |
| c N=2000 | 24 | 21/24 | 21/24 | 1.00 | 0 | 0 | 0.973 | 0.045 |
| d seed 1 | 24 | 23/24 | 21/24 | 0.92 | 0 | 2 | 0.888 | 0.077 |
| e seed 2 | 24 | 21/24 | 21/24 | 1.00 | 0 | 0 | 0.929 | 0.047 |

## Horizon (b): does 400 years understate failure?
- Viable at 400 but failing in years 400-800 (year_of_min > 400): 0 of 21 viable-at-400 draws []
- Draws whose 800-year population minimum falls after year 400 (any verdict): 9/24
- Draws whose burn-in minimum is identical in (a) and (b) (same RNG path): 24/24
- Other (b) flips (not explained by a late minimum): []

## Which phase fails (a)
- draw 6: burn_min_rel 0.426, run_min_rel 0.099
- draw 15: burn_min_rel 0.131, run_min_rel 0.795
- draw 18: burn_min_rel 0.187, run_min_rel 0.232
- Draws whose run phase newly drops below 0.2 only in years 400-800: [18] (verdict already non-viable via burn-in if listed above)

## Seed noise (d, e)
- Draws whose verdict is not unanimous across seeds 0/1/2: 2/24 [15, 18]
- Median within-draw SD of min_rel across seeds: 0.046; total SD of min_rel across draws x seeds: 0.285
- Within-draw (seed) share of min_rel variance: 0.05
- Mean seed-only disagreement rate (d,e vs a): 0.04
- T=800 disagreement rate 0.00 (below the seed-noise rate; nothing left to attribute)
- N=2000 disagreement rate 0.00 (below the seed-noise rate; nothing left to attribute)
- Pooled 3-seed viable share: 65/72
