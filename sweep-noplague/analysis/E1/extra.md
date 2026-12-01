# E1 extra analysis

LHS samples with a record: 250 (completed 246, errors 4: 4 burn-in extinction pop0=0, 0 other)
Baseline: viable=1.0 min_rel=1.031

## Viability
- completed runs: 196/246 viable = 0.797 (95% Wilson 0.742-0.842)
- adjusted (pop0=0 errors counted non-viable): 196/250 = 0.784 (0.729-0.831)
- failures among completed: 50; burn-in (phase 1) 24, run (phase 2) 26, ledger-only (3) 0; plus 4 burn-in extinctions (errors)
- aborted (model early stop) among completed: 40

## Viability by settled yield:seed band (completed runs)

| band | n | viable | share |
|---|---|---|---|
| <3 | 50 | 24 | 0.48 |
| 3-4 | 95 | 75 | 0.79 |
| 4-5 | 58 | 54 | 0.93 |
| 5-6 | 29 | 29 | 1.00 |
| >=6 | 14 | 14 | 1.00 |
| NaN | 0 | 0 | |

## min_rel quantiles (completed)
- q0=0.000, q5=0.069, q10=0.094, q25=0.266, q50=0.623, q75=0.885, q90=1.016, q95=1.023, q100=1.031
## year_of_min for failures (run-year index)
- q0=0, q5=0, q10=5, q25=38, q50=136, q75=255, q90=394, q95=397, q100=399
- run-phase failures only: q0=19, q5=38, q10=70, q25=127, q50=188, q75=300, q90=395, q95=398, q100=399

## Top 10 separators (viable vs non-viable, n=250, pop0=0 errors as non-viable)
|factor|r_pb|mean_norm(viable)-mean_norm(nonviable)|
|---|---|---|
| dairy_bu_acre | +0.271 | +0.190 |
| Y_max_q3 | +0.245 | +0.172 |
| basket_grain | -0.197 | -0.138 |
| leach | -0.171 | -0.120 |
| theta_h | -0.171 | -0.120 |
| acres_per_team | -0.163 | -0.114 |
| dues_share_en | +0.162 | +0.113 |
| a0 | +0.150 | +0.105 |
| kcal_adult_day | +0.146 | +0.103 |
| second_good_labour | -0.144 | -0.101 |

(|r_pb| above ~0.124 is nominally significant at 5%; 178 factors tested.)
