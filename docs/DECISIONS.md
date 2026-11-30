# Decisions taken during the Stage 1a build

Each decision that goes beyond the spec v1.2 was discussed with an independent Sonnet adviser. Each has a
provisional solution, and the code from before it is saved as a `pre-decision/...` branch, so it can be
reversed. They are provisional until you review them.

## D-1 Second good: wool becomes a labour-saving input (branch `pre-decision/D1-composite-wool`)

**Problem.** Spec §1.10 makes the composite "labour-days plus a wool input". With the sourced coefficients
(36 kg wool and 115 days per unit; about 1 sheep per acre of pasture net of oxen), wool covers only about a
quarter of composite demand. This caused two artefacts:
- The composite price rose to about 4× its labour cost. Through the Laspeyres renormalisation, the real
  grain price fell to about 0.35, roughly tripling the grain burden of fixed nominal dues.
- Households without wool could do no by-employment, the main channel by which grain reaches those below
  subsistence.

The result was 55% chronically hungry while output stood at 4× need, and population collapse.

**Options considered.**
- (A) Labour-only composite, with own wool lowering labour per unit.
- (B) A third good, wool, with its own market.
- (C) Fixed cloth and tools shares.
- (D) Keep the spec and re-anchor prices on grain, which makes H8 trivial.

**Adviser:** recommends (A). It matches putting-out and Levine's wage-earning cottagers, keeps H8 and H11
measurable, and costs one parameter. (B) keeps the wool shortage and adds parameters. (D) builds in the
landless' starvation.

**Provisional solution (A).** The composite costs `second_good_labour` days a unit from labour alone. With
own wool, a unit costs (1 − `wool_saving`) × that and uses `wool_per_cloth` kg. `wool_saving` is a new
fr, centre 0.5, unsourced, swept (fr: 30 → 31). Lords' wool is worked by hired slack labour first.
By-employment is capped at the sourced `byemp_days` per household per year.

**To flag in the report.**
- The softened wool input.
- The Laspeyres anchor's sensitivity to composite-price shocks.
- By-employment access is universal, so the landless income share and the `wool_saving` sweep (0 and the
  high end) are reported.
- Pasture earns a rent through the wool cost advantage.

## D-2 Reduced confirmatory ensemble (branch `pre-decision/D2-reduced-ensemble`)

**Problem.** The pre-registered protocol is N_init = 200 per corner per arm, N = 2,000 households and a
grouped Sobol design with base 128 × 10 seeds. That is about 15-20k runs, or 40 CPU-hours. The build
environment has 2 cores and a session cannot run that long.

**Adviser:** run a reduced confirmatory look, keep the inferential logic, and be explicit about lost power.

**Provisional solution.**
- **Ensemble size:** N_init = 50 (the same draws and seeds in every arm, null and corner, so the CRN pairing
  holds), at N = 1,000 households.
- **Full-size check:** the first 20 draws are rerun at N = 2,000 for arms (a) and (L) in the English
  corner. Any pattern whose sign or verdict flips between sizes is marked size-sensitive.
- **Nulls, widths, mediator and soil 2×2** use the same 50 draws.
- **Sobol (H5):** base 32, 3 seeds. Groups fixed before running: route-κ {a0-a3, θ_χ, θ_rev}, power
  {S_v0, g_s, δ_s, C_l, β_b, c_C}, random {λ_p, c_e, p_u, r_risk, θ_o, f0}. Labelled exploratory-reduced.
- **Struct sweep:** 10 constants chosen before any confirmatory run, at ±50%, with 10 paired draws: χ*,
  r_pc, r0, w*, H_her, h_arb, K_bid, w_max, dues-step, custom_lag. The other struct constants are untested
  until the full run.
- **Reporting:** effect sizes with 95% paired-bootstrap CIs and the minimum detectable effect. An
  underpowered or degenerate pattern is reported as **inconclusive**, not unsupported.

**Unchanged:** every threshold and pass/fail rule, the CRN pairing, the corners and nulls, and one look.

**Look budget:** two looks. This reduced run is look 1. The full-size run is look 2 and supersedes it.

## D-3 Lords spend their surplus; grain loans (branch `lord-sales`; pre-decision state is `viability-window`)

**Problem.** Measured from the start of the burn-in, 0 of 300 prior draws were viable, including inside the
historical harvest:seed window (`docs/results/VIABILITY_WINDOW.md`). About 60% of households starved while
lords and large holders held several years of grain, and spoilage exceeded consumption. The model had no channel
from surplus stocks to deficit households.

**Decided by the user (2026-11-30):** lords sell surplus on the local market, driven by their high propensity
to consume (which should follow from their role, not be asserted) and by selling off old grain that would
otherwise be lost. Add grain loans.

**Provisional implementation (my choices, flagged).**
- **Lords' spending.** A lord holds back a reserve: a year's maintenance, demesne seed and last year's wage
  bill. Grain above it is offered for the composite, spread evenly over the goods sessions left before the next
  harvest. The composite bought is consumed, not resold. No propensity parameter: the rule follows from
  - rent income, which carries no production cost beyond the reserve;
  - stored grain only spoils;
  - the lord has no other use for grain in Stage 1a except lending.

  The role derivation proper (retinue, hospitality and status competition setting a consumption level) is
  deferred. In effect this is a marginal propensity to consume of 1 out of surplus above the reserve.
  - Lords hold their whole stock in their first year, until their wage bill is known.
- **Grain loans** (`terra2/credit.py`):
  - Landholders short of a quarter's basket borrow from anyone holding grain above reserve. Unmatched lord
    surplus is lent too.
  - Credit is capped by the borrower's expected net crop ÷ (1 + interest). The landless cannot pledge a crop
    and get no credit.
  - Matching is pooled and pro rata.
  - At Michaelmas: interest, then repayment from grain above next year's seed, then `default_rate` written
    off. Unpaid debt rolls over.
  - New ev parameter `loan_interest`: 0.33 (range 0.10–0.50, grade C). Revised 2026-11-30 from 0.10 after the
    user supplied an analogue: the standard grain-loan rate of about 33% a year in Mesopotamia, c. 2500 BCE
    (historycollection.com, a secondary source with no primary citation). The bounds are argued.
- **Not included:** debt-driven land sales, peasant demand above their cloth want, slack-season service
  employment, and alms. Large peasant holders still hoard and spoil what they cannot lend.

**Unchanged:** fr count (31), all thresholds, viability measured from the start of the burn-in.

## D-4 Post-plague basics (branch `postplague-basics`; pre-decision state is `lord-sales`)

**Problem.** After D-3 most in-window failures came after the plague. The diagnostic
(`docs/results/POSTPLAGUE.md`) found four basics missing or broken:
- a fresh 45% pandemic about every 200 years;
- plague that never ends;
- land rents that hardly fell while up to half the land lay vacant;
- debt compounding without limit at 33%.

**Provisional fixes.**
1. **One pandemic per run.** The arrival year is still drawn from `pandemic_hazard`; afterwards there are only
   recurrences.
2. **The plague era ends.** New ev parameter `plague_span`: 318 years (300–340, B). This is the time from the
   Black Death in 1348 to the last major English outbreak in 1665–66.
3. **Auction competition scales with supply.** Each bidder bids on at most `w_max` plots, so bidders per plot
   are about pool × w_max ÷ plots offered.
4. **Plots with too few bidders still get let.** They go at historic dues to a niche household or a landless
   household. If neither is available, they go to a holder from the bidder pool, rather than staying empty. A
   lone bidder pays the reserve, not nothing.
5. **Uncollectable debt is written off.** Debt above the borrower's expected net crop is written off each
   Michaelmas.
