# Diagnostic note: why Stage 1a runs collapse (look 1, D-2)

*30 Nov 2026. Model at commit `00c4f6b` (branch `stage1a`, labelled `stage1a-COLLAPSE`).*

The collapses come from a knife-edge, not from one bad parameter. Even at centre values, about 14 people
per 1,000 die of famine each year, and the population's lowest point is 0.36 of its t = 0 level against a
viability floor of 0.20. Any parameter that adds about 5-15 deaths per 1,000 a year pushes runs below the
floor. Joint prior draws compound: viability across the ensemble is about 3-15%.

## Top five parameters

One-at-a-time screen: each parameter at a prior bound, the rest at centre, 4 seeds, arm (a), English-type
corner, 600 households, 300 years.

| # | Parameter | Grade | Bound that collapses | Lowest population / t0 (centre 0.36) | Runs viable |
|---|---|---|---|---|---|
| 1 | `plough_acres_day` (ploughing rate, acres per team-day) | B− (recalled, not checked) | 0.5 (centre 1.0) | 0.11 | 0% |
| 2 | `pandemic_hazard` | **C** | 0.01/yr (centre 0.005) | 0.16 | 25% |
| 3 | `leach` (N leaching rate) | **C** | 0.5 (centre 0.1) | 0.18 | 25% |
| 4 | `pi_mu_quiet` (inflation, quiet regime) | B− | 0.7%/yr (centre 0.2%) | 0.20 | 50% |
| 5 | `pi_w` (missed-window penalty) | fr, argued centre (effectively **C**) | 0.375 (centre 0.25) | 0.22 | 50% |

- **Next tier:** `reap_acres_day` (C), `byemp_days` (C), `phi` (fr), `tending_days` (C), `recur_mort` (B).
- **Ensemble cross-check:** a standardised regression over 528 runs puts `leach` first, then
  `seed_per_acre` and `spoilage` (C). That regression is noisy, with about 130 parameters against 528 runs.

## The arithmetic of collapse

All rates are per 1,000 person-years, from traces of the same runs.

| Case | Births | Plague deaths | Famine deaths | Hungry share | Sowing undone | Sowing late | Soil N (kg/ha) | Yield (bu/acre) |
|---|---|---|---|---|---|---|---|---|
| Centre | 47 | 2.5 | 13.9 | 0.10 | 0.4% | 37% | 191 | 10.8 |
| Ploughing 0.5 | 53 | 0.3 | 29.2 | 0.17 | 21% | 69% | 229 | 5.8 |
| Pandemic 0.01 | 48 | 10.1 | 12.6 | 0.08 | 0.3% | 42% | 198 | 10.2 |
| Leaching 0.5 | 47 | 1.1 | 17.7 | 0.11 | 1.2% | 51% | 58 | 3.7 |
| Inflation 0.7% | 47 | 1.6 | 16.3 | 0.11 | 0.5% | 36% | 195 | 10.6 |
| π_w 0.375 | 50 | 1.4 | 20.3 | 0.14 | 0.9% | 42% | 200 | 9.3 |

- **Baseline.** Famine mortality is `famine_slope` (0.25) × shortfall. A hungry household's shortfall
  averages about 55%, so it loses about 14% of its members a year. That single term is the region's main
  check.
- **Ploughing.** Ploughing a cropped acre takes twice as many team-days. Pooled teams cannot cover it, so 21%
  of sowing is never done. Yields fall to 5.8 bu an acre against 2.75 bu of seed, and famine doubles.
- **Leaching.** Equilibrium soil N falls from 191 to 58 kg/ha and the saturation term from 0.83 to 0.59.
  With manure lost too, yields fall to about 3.7 bu an acre, barely above seed, while a third still goes to
  dues.
- **Pandemic.** About 2.8 pandemics in 300 years instead of 0.8, each killing 35-55%, plus a recurrence
  tail. Recovery at 0.5-0.8% a year cannot keep up.
- **π_w.** About 40% of sowing is done late even at centre values, a structural peak-labour squeeze. The
  yield penalty rises from about 9% to about 16%, and arrears exits rise by half.
- **Inflation.** Weakest evidence: within 4-seed noise.

## Why an island makes this worse

- **No grain imports.** The region takes the whole common weather shock; spoiling storage is the only
  buffer.
- **No migration.** The landless cannot leave, so a shortfall becomes famine deaths. Nobody moves in after
  a plague, so recovery relies on slow, niche-limited births. The migration terms of the population ledger
  are zero.
- **No outside credit.** A household that eats its seed cannot borrow; its next crop scales with the seed
  it has. Arrears to the lord are the only credit, and they end in exit and re-binding: about 1,800 exits
  and 1,550 re-bindings per 300 years at centre values.
- **No outside demand.** By-employment sells only inside the region, at a fixed 15% budget share. There is
  no cloth or wool export and no town.
- **A dead-end lord sector.** Lords hoard grain and trade it only for cloth. Political spending vanishes.
  There is no charity, poor relief or state.
- **One locality.** Every plague recurrence and every bad year hits the whole population at once; national
  figures average over places hit at different times.
- **Small population.** About 1,000 households, against a floor measured from a post-burn-in peak.

## Model-internal factors

- `famine_slope` (0.25) is an implementation convention that does most of the killing. It was not in the
  struct sweep.
- About 37% of sowing is late even at centre values. This points to the 15-day sub-windows or limited ox
  pooling rather than to the sourced data.

## Next check

On branch `island-valves`: a sweep of `famine_slope`, crossed with a grain-import and cloth-export trade
valve and a migration valve. It tests how much of the viability gap is the island effect.
