# Sweep: TERRA2 viability without the plague

**Question.** With the plague switched off, what share of prior parameter draws is viable, and what drives
non-viability?

**Defaults chosen (the user could not be asked mid-sweep):**
- arm (a), English corner, N = 1,000 households;
- 400 years after the 50-year burn-in; T = 800 is checked as an artefact test;
- `plague=False`;
- all other mechanisms on: open economy, demand-driven extraction, land-use conversion, credit and lord
  spending.

**Model.** /home/claude/terra2 (branch `lord-demand`), wrapped as `sweep-noplague/model.py` (sha256 7dcebd5c663d43892ab2f33ace74dae5ea63283af68adcf9464efb1d04bab4d5).

**Target result.** Non-viability, i.e. `viable == 0` under the two-part rule:
- the burn-in never falls below 0.2 × its starting population;
- the run never falls below 0.2 × the t0 population;
- ledgers close.

The continuous metric is `min_rel` = min(burn-in minimum ÷ start, run minimum ÷ t0).

**Prior.** Uniform over the register range for every fr and ev parameter, as in `sample_draw`, with the
consistency rescaling applied.

**Hypotheses, from earlier sweeps with the plague on:**
- **H1 Productivity:** `Y_max_q1–3`, `peasant_yield_ratio`, `total_days_acre`, `seed_per_acre`. Low
  yield:seed means unviable.
- **H2 Demography:** `marr_age_ready`, `tfr_marital_peasant`, `survival_25`, `infant_mort`, `e25`. Slow refill
  and natural decrease.
- **H3 Town drain:** `mig_resp`, `urban_excess_death`, `urban_share`, `urban_prod`, `urban_fert`. A
  population sink.
- **H4 Hunger response:** `theta_h`, `famine_slope` (struct), `spoilage`. Herd culling and famine spirals.
- **H5 Mechanisms**, knocked out as switches: `open_economy`, `demand_extraction`, `land_use_live`, `credit`,
  `lord_spend`; the town is knocked out by `urban_share=0` with `mig_resp=0`.

**Stages:**
- **E** (robustness, how common): LHS over all fr and ev parameters, 2 × 250 samples with different seeds,
  split across two workers. Viability share overall and by settled yield:seed band; burn-in against run
  failures.
- **A** (screen): Morris on about 14 candidate factors from H1–H4, 8 trajectories.
- **K** (mechanism necessity over the prior): 60 LHS draws, each run with every knockout.
- **X** (artefacts): T = 800 against 400, N = 2,000 against 1,000, and seed replicates, on 30 draws.

## Decisions log
- Plague off for the whole sweep (the user's request).
- 400-year horizon for speed; X tests 800.
