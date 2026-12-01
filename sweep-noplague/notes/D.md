# Stage D: mig_resp threshold × Y_max_q3 (plague off)

Factorial: mig_resp {0.05–0.25, 5 levels} × Y_max_q3 {25,30,38} × 2 seeds. Two contexts, 32 runs each, 0 errors, 0 missing (analysis/D/grid.py).

**Others at centre (specs/D.json):** all viable, min_rel 0.98–1.03, with town_share running 0.18 to 0.30. No threshold up to 0.25 at any Y. The variance shares here are noise.

**At the Morris point A-mor-0-13 (specs/Dctx-D.json):** 17 factors off-centre, including seed_per_acre 4.0, Y_max_q2 16, spoilage 0.143, tfr 4.25, urban_fert 0.7 and urban_prod 1.33.

| mig_resp | Y=25 min_rel (viable) | Y=30 | Y=38 |
|---|---|---|---|
| 0.05 | 0.55 (1.0) | 0.83 | 1.02 |
| 0.10 | 0.24 (0.5) | 0.88 | 1.00 |
| 0.15 | 0.10 (0) | 0.50 | 0.89 |
| 0.20 | 0.10 (0) | 0.41 | 0.66 |
| 0.25 | 0.10 (0) | 0.39 | 0.60 |

All failures are run-phase, with town_share at about 0.30–0.34. Variance shares: Y_max_q3 0.63, mig_resp 0.30.

**Thresholds (min_rel = 0.2):** at Y=25, mig_resp ≈ **0.115**, 55% of the register range [0.01, 0.20] and just above the centre of 0.105. At Y=30 and 38 there is none up to 0.25, which is itself beyond the register.

**Verdict:** the town drain is lethal only on a fragile low-yield, high-seed base. It is conditional, not general.
