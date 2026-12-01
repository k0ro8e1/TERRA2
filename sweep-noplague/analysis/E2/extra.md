# E2 extra analysis

- runs in results: 251 (errors 5), LHS rows analysed: 245
- first error: RuntimeError: non-positive reference population: pop_start=5579.0, pop0=0.0 | 449040/model-sweep~g2/skills/sweep/scripts/run_shard.py", line 48, in _one
    res = _RUN(dict(r["params"]))
  File "/home/claude/terra2/sweep-noplague/specs/../model.py", line 177, in run
    return summarise(m, cfg.years
- baseline: viable=1.0, min_rel=1.031

## Viability
- viable share 188/245 = 0.767 (95% Wilson 0.711-0.816)
- errors: 5 are burn-in extinction (pop0=0, model raises instead of returning); 0 other. Counting extinctions as burn-in failures: 188/250 = 0.752 (95% Wilson 0.695-0.801)
- failures: 57; burn-in (phase 1) 33, run (phase 2) 24, ledger-only (phase 3) 0
- aborted (model early stop): 47; ys_settled NaN: 0

## Viability by settled yield:seed band
| band | n | viable | share | 95% CI | burn fails | run fails |
|---|---|---|---|---|---|---|
| <3 | 66 | 24 | 0.36 | 0.26-0.48 | 30 | 12 |
| 3-4 | 83 | 69 | 0.83 | 0.74-0.90 | 2 | 12 |
| 4-5 | 51 | 50 | 0.98 | 0.90-1.00 | 1 | 0 |
| 5-6 | 31 | 31 | 1.00 | 0.89-1.00 | 0 | 0 |
| >=6 | 14 | 14 | 1.00 | 0.78-1.00 | 0 | 0 |

## min_rel quantiles
q0=0.000, q5=0.028, q10=0.088, q25=0.301, q50=0.610, q75=0.865, q90=1.006, q100=1.035

## year_of_min (run index) for failures
q0=0, q25=19, q50=113, q75=221, q100=392
run-phase failures only: q0=24, q25=148, q50=190, q75=305, q100=352

## Top 10 separators (viable vs non-viable)
r_pb = point-biserial correlation with viable; dnorm = (mean_viable - mean_nonviable)/(high-low)

| param | r_pb | dnorm | mean viable | mean non-viable |
|---|---|---|---|---|
| dairy_bu_acre | +0.326 | +0.224 | 1.609 | 1.161 |
| mig_resp | -0.266 | -0.182 | 0.09771 | 0.1323 |
| fallow_share | +0.213 | +0.145 | 0.3151 | 0.2569 |
| theta_h | -0.205 | -0.139 | 0.8691 | 0.9946 |
| seed_per_acre | -0.189 | -0.129 | 2.935 | 3.193 |
| pi_w | -0.182 | -0.124 | 0.2412 | 0.2722 |
| Y_max_q3 | +0.181 | +0.124 | 35.61 | 33.14 |
| c_m | +0.155 | +0.106 | 1.025 | 0.9197 |
| quality_share_q3 | +0.149 | +0.102 | 0.2048 | 0.1845 |
| feed_conv | +0.148 | +0.101 | 0.1523 | 0.1421 |

(|r| > 0.125 is nominally significant at 5% for n=245; 178 params tested)
