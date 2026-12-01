# KP paired knockout comparison (40 LHS draws, seed 404, plague off)

Runs ok: 280, errors: 0. Intact draws: 40; intact viable: 27/40.

| knockout | pairs | viable intact | viable KO | V->NV | NV->V | median d min_rel | median d (intact-viable) | median d (intact-NV) | KO lower min_rel |
|---|---|---|---|---|---|---|---|---|---|
| no_town | 40 | 27 | 36 | 0 | 9 | +0.0471 | -0.0029 | +0.2361 | 15/40 |
| no_open_economy | 40 | 27 | 25 | 4 | 2 | -0.0207 | -0.0966 | +0.0037 | 26/40 |
| no_demand_extraction | 40 | 27 | 30 | 0 | 3 | -0.0003 | -0.0064 | +0.0225 | 20/40 |
| no_land_use | 40 | 27 | 30 | 1 | 4 | -0.0726 | -0.1786 | +0.0892 | 27/40 |
| no_credit | 40 | 27 | 24 | 3 | 0 | -0.0198 | -0.0344 | -0.0077 | 28/40 |
| no_lord_spend | 40 | 27 | 30 | 1 | 4 | -0.0359 | -0.0800 | +0.0154 | 28/40 |

## Flipping draws

- **no_town**: V->NV draws []; NV->V draws [5, 7, 9, 13, 18, 24, 26, 33, 35]
- **no_open_economy**: V->NV draws [2, 11, 21, 25]; NV->V draws [24, 33]
- **no_demand_extraction**: V->NV draws []; NV->V draws [24, 26, 34]
- **no_land_use**: V->NV draws [22]; NV->V draws [7, 13, 24, 26]
- **no_credit**: V->NV draws [8, 22, 30]; NV->V draws []
- **no_lord_spend**: V->NV draws [22]; NV->V draws [7, 13, 24, 26]

## Town knockout and non-viable draws

Intact non-viable draws: 13; rescued by no_town: 9.

| draw | min_rel intact | min_rel no_town | fail_phase intact | fail_phase no_town | town_share intact |
|---|---|---|---|---|---|
| 1 | 0.037 | 0.089 | 1.0 | 2.0 | 0.060 |
| 3 | 0.008 | 0.006 | 1.0 | 1.0 | 0.006 |
| 5 | 0.094 | 0.557 | 2.0 | 0.0 | 0.215 |
| 7 | 0.099 | 0.650 | 2.0 | 0.0 | 0.369 |
| 9 | 0.107 | 0.402 | 1.0 | 0.0 | 0.237 |
| 13 | 0.100 | 0.607 | 2.0 | 0.0 | 0.552 |
| 18 | 0.098 | 0.537 | 2.0 | 0.0 | 0.330 |
| 24 | 0.198 | 0.324 | 1.0 | 0.0 | 0.229 |
| 26 | 0.097 | 0.262 | 2.0 | 0.0 | 0.093 |
| 27 | 0.011 | 0.088 | 1.0 | 2.0 | 0.175 |
| 33 | 0.145 | 1.020 | 2.0 | 0.0 | 0.322 |
| 34 | 0.092 | 0.165 | 2.0 | 2.0 | 0.199 |
| 35 | 0.099 | 0.335 | 1.0 | 0.0 | 0.188 |

Intact fail_phase counts: {"1.0": 6, "2.0": 7}
