# model-builder notes: sweep-noplague/model.py

Wrapper only. Nothing under terra2/terra2/ was changed (`git status terra2/` is clean on branch lord-demand).
model.py sha256: 7dcebd5c663d43892ab2f33ace74dae5ea63283af68adcf9464efb1d04bab4d5

## Interpretive decisions
1. **Factor set.** Every `R.select("core")` param with cls in {FR, EV} and `lo is not None` (178 params, all
   fr/ev have ranges). Each one is always passed as an override, at its register centre `.value` if absent
   from params. This is identical to the model's own defaults for absent names, so fidelity is exact.
2. **Unknown keys raise ValueError.** Only fr/ev names, `seed`, `years`, `n_hh`, `plague` and the five switches
   are accepted. Struct parameters such as `famine_slope` (listed under H4 in the brief) are therefore
   *rejected*. The brief says to pass only fr/ev values as overrides. If the sweep needs struct factors, the
   wrapper must be extended deliberately.
3. **Out-of-range values are allowed.** For example `urban_share=0` with `mig_resp=0` for the H5 town knockout.
   Non-finite values raise an error.
4. **`_consistency`** (from terra2.experiments) is applied to the full override dict after defaults are
   filled, so a pair is rescaled even if only one member was given. The rescaled values are what the model
   sees, which can differ from the values the caller sent.
5. **Ints and bools are validated.** seed must be >= 0. years and n_hh must be >= 1. Switches and plague
   accept bool or 0/1.
6. **Fixed config.** arm="a", corner="en". Every other Config field stays at its default: burn_in=True,
   market_live=True, trade_valve/migration_valve False, etc. During the burn-in the model itself forces plague
   off and runs arm-(0) rules.
7. **viable.** This is the two-part rule (observe.viable_two_part): burn-in min >= floor·pop_start, AND run min
   >= floor·pop0, AND every ledger residual <= CONST["ledger_tol"] (1e-9). It is computed directly, and it
   matches observe.py.
8. **viable_start** = min over (burn-in + run) pop >= floor·pop_start, **and ledgers close**. This follows
   observe.viable with burn_pop, which also includes the ledger condition.
9. **fail_phase**: 0 viable, 1 burn-in floor broken (takes precedence when both are broken), 2 run floor
   broken, 3 = floors fine but a ledger residual > 1e-9 (an extra code not in the brief; never seen so far).
10. **Model early stop.** `Model.run` stops once pop < floor·abort_floor·pop0 (= 0.1·pop0). Such runs are already
   non-viable. All run statistics then cover only the recorded years: final_rel is the population at the
   stop, and the means/medians cover the shortened run. The flags `years_run` and `aborted` (years_run <
   years) mark these runs.
11. **year_of_min** = 0-based index into the run (years after t0) of the first minimum. It excludes the
   burn-in.
12. **ys_settled** = median of the last 10 burn-in yield_seed values. **ys_late** = median over run years
   n//2 onward.
13. **town_share_mean** = mean over years of pop_town / pop. pop includes town (pop0 is defined as rural
   persons + T.pop).
14. **wage_basket_trend** = mean(last 50 recorded years) / mean(first 50). If the run is shorter than 100
   years the windows overlap (window = min(50, n)). If the first-window mean is <= 0 or NaN, the trend is NaN
   and `wage_basket_zero_start` = 1.
15. **Means skip NaN years.** Per-series NaN counts are returned as `nan_years_*`. An all-NaN series gives
   NaN instead of an exception (this is possible e.g. for town_income_gap in a no-town knockout). Check 2
   requires finite outputs over prior draws.
16. **Extra outputs.** town_income_gap_mean, plus the flags years_run, aborted, burn_years, missed_mean,
   withholds_total, flights_total, colonised_total, plague_events (pandemic+plague events, expected 0). The
   model has no explicit clamp counters, so these are the closest diagnostics.
17. **Errors.** No broad exception handling: model errors propagate. The wrapper raises RuntimeError on an
   empty run record, a non-positive pop_start/pop0, or a negative population.
18. **Fidelity.** Model builds its own register exactly as a direct call would (no shared register object).

## Check results (check_model.py, see notes/check_results.json)
- 0 wrapper hygiene: PASS.
- 1 centre, seed 0, 400y: PASS. viable=1, min_rel=1.0310, burn_min_rel=1.0349, run_min_rel=1.0310,
  final_rel=1.198, t0_rel=1.237, ledger_max=3.9e-15. The run minimum is at t0 (year_of_min=0).
- 2 eight prior draws (rng 1, 200y): PASS, all outputs finite. 7/8 viable; min_rel ranged 0.16–1.00.
- 3 horizon 800 vs 400: no flip (viable 1 -> 1, min_rel unchanged at 1.0310).
- 4 fidelity: PASS, relative difference 0 (bit-identical) between run() and a direct Model call.

## Timing
- One run at 400y + 50y burn-in with n_hh 1000 takes about 11.4 s standalone (and 23.5 s when two runs share
  the machine).
- A 200y run takes about 6 s standalone.
- A 2-process Pool gave roughly no throughput gain: total CPU time ≈ wall time, so the 2 reported cores
  behave like about 1 effective core. Budget the sweep on about 11 s per 400y run, serial.
