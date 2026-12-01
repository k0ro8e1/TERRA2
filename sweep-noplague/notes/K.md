# Stage K: mechanism necessity (plague off)

**Built:** this is a switch-only branch, so there is no variant file. K0: 7 centre runs. KP: 40 LHS draws over all 178 factors.json ranges (seed 404, model seed = draw index), each run intact and under each of 6 knockouts, 280 runs (`runs/KP/make_kp.py`). 0 errors, `missing.jsonl` empty.

**Centre (K0):** intact min_rel 1.031. The centre stays viable under every knockout. Changes in min_rel: no_lord_spend -0.090, no_open_economy -0.053, no_credit -0.040, no_land_use -0.012, no_demand_extraction -0.003, no_town +0.000.

**Across the prior (27/40 intact viable):**

| knockout | viable KO | V->NV | NV->V | median Δmin_rel |
|---|---|---|---|---|
| no_town | 36 | 0 | 9 | +0.047 |
| no_open_economy | 25 | 4 | 2 | -0.021 |
| no_demand_extraction | 30 | 0 | 3 | -0.000 |
| no_land_use | 30 | 1 | 4 | -0.073 |
| no_credit | 24 | 3 | 0 | -0.020 |
| no_lord_spend | 30 | 1 | 4 | -0.036 |

**Verdicts:**
- **Town: harmful to viability.** Removing it rescues 9 of the 13 non-viable draws and never breaks a viable one. The draws it rescues have intact town shares of 0.09 to 0.55, which points to a migration sink. Draws 1, 3 and 27 collapse in the first years whatever is switched off, which suggests a productivity cause.
- **Credit: necessary.** It is the only mechanism whose removal flips draws one way only, 3 viable to non-viable and none back.
- **Open economy: mostly necessary.** 4 draws flip viable to non-viable and 2 flip back.
- **Land use and lord spending: mixed.** Both are supportive in viable draws (Δ -0.18 and -0.08) but harmful in marginal ones. Each rescues the same draws (7, 13, 24, 26) and breaks draw 22.
- **Demand extraction: neutral to mildly harmful** (3 rescues).

**Anomalies:** intact min_rel values cluster at about 0.09–0.10 because the model stops a run early at its population floor, so min_rel is cut off below that level. 9 of the 13 failures are aborts.
