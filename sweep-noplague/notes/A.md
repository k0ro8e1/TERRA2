# A — Morris screen, 20 factors, plague off (min_rel)

There were 169 runs: 8 trajectories × 21 points plus the base. 0 errors, missing.jsonl empty. Only 1 of 168 points was non-viable. So this measures sensitivity around a viable centre, not a map of failure. Tables are in analysis/A, analysis/A-final_rel and analysis/A-ys_settled. Robustness checks are in analysis/A/ee_robust.txt and flips.csv.

**min_rel μ\* (σ/μ\*):** mig_resp 0.25 (1.4, sign −), theta_h 0.20 (1.1, −), total_days_acre 0.19 (1.5, +), Y_max_q3 0.18 (1.3, +), Y_max_q1 0.17 (1.9, sign −, counterintuitive), Y_max_q2 0.17 (1.3, +). Most of the μ\* for mig_resp, Y_max_q1/q3 and total_days_acre comes from the one collapsing trajectory (traj 0). By median |EE| the steadiest drivers are theta_h 0.14, marr_age_ready 0.12 (σ/μ\* 0.8, monotone −), survival_25 0.11 and tfr_marital_peasant 0.09.
**final_rel:** theta_h 0.58, Y_max_q2 0.58, mig_resp 0.41.
**ys_settled:** seed_per_acre 2.89 (monotone −), theta_h 1.13, Y_max_q3 0.97, Y_max_q2 0.91.

**Flips (traj 0):**
- Moving mig_resp from 0.073 to 0.20 (level 1/3 to 1) took min_rel from 0.63 to 0.096, non-viable in phase 2 (the run).
- The next step, Y_max_q3 from 25 to 38.3 (level 0 to 2/3), restored viability (0.57).

So the town-migration drain kills only when grain yields are low.

**Odd findings:**
- lag_assart and recur_mort have exactly zero effect. recur_mort is expected with the plague off. lag_assart looks inactive and should be checked.
- Y_max_q1 has a negative μ, and total_days_acre a positive one.
- min_rel tops out near 1.03, so it only registers decline.

NEEDS-FOLLOWUP: a mig_resp OAT over 0.07–0.20 crossed with Y_max_q3 at 25 / 30 / 38, to find the flip threshold.
