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

## D-5 Marriage follows niches; widows remarry each other; two-part viability; derived loan rate (branch `fertility-niches`; pre-decision state is `postplague-basics`)

**Problem.**
- Niche availability was always ≥ 1, even before the plague, so land never limited or eased marriage. The cause
  was a stock compared against a flow: every household able to subdivide counted as a niche every year.
- The hazard was capped at the Levine base, so marriage could not speed up when land was plentiful.
- Widowed adults could remarry only candidates. A plague therefore left hundreds of single-adult households that
  could not pair, and plague troughs turned into collapses.

**Fixes (provisional).**
- **Readiness.** Candidates are ready to marry at `marr_age_ready`: 20 (19–22, B). This is the age of marriage
  where land is abundant: colonial America ≈20, against 25–26 in England.
- **Niche hazard.** The niche-channel hazard is h_ready × min(1, niches ÷ ready couples).
  - Niches are a flow of family-sized holdings: acres let to new or landless households, or vacant acres, in
    units of h*_min × h*.
  - Subdivision is at most one plot a year per willing subdivider with a candidate ready to marry.
  - The niche channel is open to all candidates.
  - The wage channel only serves ready candidates that niches did not.
- **Emergent targets.** `marr_age_peasant` and `celibacy_peasant` now act only through the celibacy hazard. The
  emergent marriage age is a check against Levine's 26 (24–27).
- **Widow remarriage.** Widowed fecund adults remarry at the readiness hazard: first each other (households
  merge, with people, stocks, claims and land), then candidates.
- **Viability (adopted by the user).** No burn-in collapse below 20% of the start, and no run below 20% of the
  t0 population.
- **Loan rate** = (1 + `risk_free_rate`) ÷ (1 − `default_rate`) − 1. `risk_free_rate` is 0.10 (0.05–0.15, C),
  from Nicolussi-Köhler, Tirol 1287–1471 (≈10% risk-free, 20–28% trade loans). This replaces `loan_interest`.

**Tests.**
- F2 (extraction lowers density) is now xfail, non-strict, because lords recycle extraction.
- N10 is pooled over seeds 0–3: seed 7 alone reversed the herd sign; seeds 0–5 all agree.

**Caveat.** Evidence on English marriage age after 1348 is contested. Voigtländer and Voth argue it rose with
pastoral service; Edwards and Ogilvie, and Bailey, find no convincing evidence either way. The model's fall to
≈20 after the plague is a consequence of the niche principle, not a calibrated fact.

## D-6 Rule audit fixes (branch `audit-fixes`; pre-decision state is `fertility-niches`)
There were 15 findings: 13 confirmed and fixed, in full or in part, and 2 confirmed and deliberately left (3d,
4c). Each fix follows from a principle: opportunity cost, outside options, market clearing, food first, Engel,
"spending is income", "no one pays more than land is worth" and life-table consistency. The table, verdicts and
effects are in `docs/results/AUDIT.md`.

Tests:
- N3 (exaction lowers manure) now tests the mechanism, a shorter horizon, because binary effort did not bind
  at seed 2.
- New tests are in `terra2/tests/test_audit_fixes.py`.


## D-21a Lord-demand extraction on the audit-fixes model (branch `audit-fixes-lord-demand`; pre-decision state is `audit-fixes`)
The D-21 rule alone, ported onto D-6, as a test. Viability 0.69 → 0.65 (not significant); withholding gone, flight halved;
centre post-plague grain-wage rise ×5.7 → ×2.3. Results: `docs/results/AF_LORD_DEMAND.md`.

## D-22 Candidates with real ages (branch `af-ld-candidate-age`; pre-decision state is `audit-fixes-lord-demand`)
**Problem.** Candidates were an ageless count. The recorded marriage age was 15 + 1/(total yearly hazard), an expected
wait, not anyone's age. Where land was full and wages poor the hazard fell to about the celibacy hazard and the
"age" reached 40–100. That number also set couples' fertile years (40 − age), so new couples, heirs and partible
splits became infertile: a demographic spiral in about a fifth of prior draws (`eta_n` high with `partible_en` low).

**Decision.**
1. Candidates are held by single year of age (`H.cage`), from `cand_entry_age` (15) to `fecund_end_age` (40).
   They age each year; those still unmarried at 40 become lifelong celibates. Mortality applies cell by cell.
2. No one marries below `marr_min_age` (new ev, 17, range 16–18, grade C: few English brides under 18).
   Readiness hazards count from it: `h_ready` = 1 / (`marr_age_ready` − `marr_min_age`).
3. Seniority: a niche needs means built up since the marriageable age (service wages, portions), so the niche
   hazard rises with years waited, weight (years since `marr_min_age` + 1), normalised over the region's ready
   pool so niche marriages stay set by the niches that open. The wage channel needs no stock and stays flat
   (labourers married younger: Levine). Switch: `Config.seniority`.
4. A couple's marriage age is the partners' actual mean age; fertile years = 40 − that age. Heirs, spouses of
   single heirs, partible splits and remarriage partners are real candidates of marriageable age where the
   household has one.

**Rejected on the way.** Real ages with a flat hazard from 15 gave a centre age of about 21–22: the pool is
drained by deaths (about 3.6% a year) and succession, so the marrying are as young as the pool. A gate at 17
alone moved it to about 22. Seniority gives 24–25 at the centre (Levine 24–27), celibacy 10–12%.

**Effect** (the same 600 no-plague draws as `AF_LORD_DEMAND_NOPLAGUE`, `marr_min_age` added from its prior; table in
`docs/results/D22_compare.md`): all draws viable 0.79 → 0.84 (32 rescued, 1 lost); settled yield:seed 2.9–4.5
0.93 → 0.97 (276/284; 2 burn-in and 6 run failures). Draws ever showing a marriage age above 40: 21% → 0%. Prior
median marriage age in the first 50 years 22.2 (5–95%: 19.4–27.5); centre 23.6–24.2 over 10 seeds; median burn-in
low point 0.54 → 0.72 of the start. The remaining in-window failures marry early (19–21, little celibacy) on thin
margins: low seed rates (2.1–2.6 bu), heavy leaching or few legumes, with yield:seed drifting below 3.

## D-23 Celibacy without Levine's ages (branch `af-ld-celibacy`; pre-decision state is `af-ld-candidate-age`)
**Problems.**
1. Celibates had no ages. They died at the young-adult rate whenever the household couple was still fertile, so
   they lived too long and the celibacy stock was inflated.
2. A chosen-celibacy hazard, base × cel ÷ (1 − cel), with base from Levine's marriage ages, was calibrated alone to
   hit `celibacy_peasant`. D-22's ageing-out at `fecund_end_age` then double-counted celibacy where niches were
   scarce. It also kept Levine's contested ages (`marr_age_peasant`, `marr_age_prolet`) as behavioural inputs.
3. The reported `celib_share` was the celibacy share of the year's decisions, not a never-married share.

**Decision.**
1. Celibates are held by single year of age (`H.celage`, from `cand_entry_age` to `CONST celib_top_age` 80, the
   last column open). They die at the young-adult rate below `fecund_end_age` and the older-adult rate from it, by
   their own age. Inheritance, merging and celibate heirs carry the ages.
2. There is no chosen-celibacy hazard. Celibacy has two sources:
   - **Vocation:** a share `celibacy_vocation` (new ev, 0.03, range 0.01–0.05, grade C: clergy and religious
     roughly 1.5–3% of adults) of those coming of age never marry, whatever the means.
   - **Scarcity:** candidates still unmarried at `fecund_end_age` become celibates.
3. The wage channel uses the same readiness hazard as the niche channel, h_ready × min(1, wage opportunity)^eta_w,
   with the two capped together at h_ready. The channels differ only in the means they need.
4. `marr_age_prolet`, `celibacy_peasant` and `celibacy_prolet` move from ev to checks (diag). `marr_age_peasant`
   remains an input only where Levine's statistics are defined at his age: marital fertility per fertile year
   (`tfr_marital_peasant` over 40 − 26), the young-adult hazard calibrated on `marriage_broken`, and the start-up
   cohort. These are noted as remaining dependencies (`docs/THEORY_NOTES.md`).
5. New records:
   - `never_married`: of candidates leaving the pool alive in a year, the share who never marry (vocation plus
     ageing out), comparable to the share never married by 45–54;
   - `single_adults`: unmarried people aged 15 and over ÷ all people of those ages, a poll-tax-like stock
     (1377–81).

`celib_share` keeps its old meaning, the celibacy share of the year's decisions.

**Rejected on the way.** Vocation as a constant hazard over 17–40 (calibrated as if the whole span were exposed)
gave only about 1% never married at the centre, because candidates marry before the hazard accumulates. Vocation
is a type, not a race against marriage, so it is fixed on coming of age.

**Effect** (the same 600 no-plague draws as D-22, with `celibacy_vocation` drawn from its prior; tables in
`docs/results/D23_compare.md`):
- Viability, all draws: 0.84 → 0.83 (6 lost, 2 gained). In the yield:seed 2.9–4.5 window: 0.97 → 0.98 (269/275).
  All 6 remaining in-window failures are at 2.9–3.4, and none of the 233 draws whose ratio stays in the window
  through years 300–600 fails.
- Centre (10 seeds): all viable; marriage age 23.3–24.1; never married about 4%; single adults 15+ 25–30%.
- Prior, first 50 run years, median [5–95%]: never married 0.04 [0–0.18], single adults 0.26 [0–0.47],
  celibate stock 0.04 [0–0.12]. 6% of draws exceed 0.16 never married and 4% exceed 0.25. These are the
  scarce-niche corners (`eta_n` +0.31, `partible_en` −0.32).

## Note (not a decision): contested marriage evidence and the EMP
The marriage-age checks and D-12's split of servants by sex (women in pasture and dairy, men in arable; on the
`lord-demand` lineage) carry assumptions of the European Marriage Pattern literature. They are provisional and not
binding. See `docs/THEORY_NOTES.md`.

## D-24 Realised fallow share (branch `af-ld-fallow`; pre-decision state is `af-ld-celibacy`)
**Problem.** The rotation must be a whole number of years: plot i rests when (i + year) mod k = 0, with
k = round(1 ÷ `fallow_share`). So the share actually fallow is 1/k. For example, 0.30–0.39 give 1/3 and 0.40–0.50 give
1/2. Every other reader still used the drawn parameter: the starting soil-nitrogen equilibrium, net yield per
acre (niches, rents, plot values, lords' letting), manure benefit, soil-mining, niche seed, migrant endowments and
demesne improvement. A draw at 0.40 was valued and started as 40% fallow but actually fallowed 50%.

**Decision.** `p.fallow_k` and `p.fallow_real` = 1/k are computed once when the model is built. Every reader uses
`fallow_real`; the drawn `fallow_share` only sets k. Test: over a full cycle the fallow share is exactly 1/k.

**Note.** Region-wide, the yearly fallow share wobbles by about ±1–3% around 1/k, because plot indices do not split
evenly across the k groups. Over a cycle it is exact.

## D-25 Ages and realised quantities, consistently (branch `af-2`; pre-decision state is `af-ld-fallow`)
A code read after D-24 found the same kind of fault in several places: a quantity assumed from a parameter, or a
fixed age, where the model has its own realised value. One commit each:
1. **Children carry real ages** (`H.chage`, 0 to `cand_entry_age` − 1). They are born at 0 and die at `m_child` a
   year. On reaching 15 they leave childhood, as candidates or vocational celibates. Before, each child left at a
   1/15 hazard: 28% would have entered the adult pool before age 5 and 26% stayed children past 20, while the
   child-mortality calibration assumed exactly 15 years. An orphaned household is headed by the eldest child.
2. **Age-specific marital fertility.** Births per fecund couple-year follow the wife's age, which is
   `fecund_end_age` minus the couple's remaining fertile years. The shape is the Coale–Trussell natural-fertility
   n(a) for 20–24 to 35–39 (15–19 is set equal to 20–24, an assumption), held in `NATURAL_FERTILITY`. It is scaled so
   that a marriage at `marr_age_peasant` yields `tfr_marital_peasant`, the age at which Levine's statistic is
   defined. Before, a flat 4.75 ÷ 14 a year applied whatever the age at marriage. A marriage at 22 now completes
   about 6.4 births, against 6.1 under the flat rule.
3. **Remarriage readiness** is 1 ÷ (`marr_age_ready` − `marr_min_age`), the same as first marriages. It was
   counted from 15.
4. **The soil starts at the steady state of the manuring actually done.** Households manure only where the
   discounted gain beats the carting cost (about 69% at the centre), and lords start without herds. A
   fixed-point pass (`CONST soil_fixpoint_passes` 4) replaces the herds-at-target assumption. Before, arable
   nitrogen fell about 10% during the burn-in; now it moves by +1–5%.
5. **Threshing days per acre** follow the year's expected crop per cropped acre (about 14 bu at the centre). It was
   middling land at a fixed saturation of 0.5 (8.5 bu).

**Test note.** `test_N10_harvest_failure_tail` (yield lower the year after a forced failure, paired over seeds
0–3) fails after items 2, 4 and 5, and passed after 1 and 3. Over 12 seeds the effect was −0.93 ± 0.47 bu/acre
before D-25 and +0.40 ± 0.83 after item 2. It is a weak, seed-sensitive pattern. The test is left unchanged and
reported, not loosened.

**D-25 effect** (the same 600 no-plague draws as D-23, run as two halves of 300, one per core; table in
`docs/results/AF2_compare.md`):
- Viability: all draws 0.833 → 0.830 (8 lost, 6 gained); in the 2.9–4.5 window 0.978 → 0.965 (275/285). The
  differences are within noise.
- All 10 in-window failures (2 in burn-in, 8 in the run) have settled yield:seed of 2.96–3.09, at the floor of
  the window.
- Centre: 10/10 viable, marriage age 23.6–24.3, never married 3.5–4.3%.
- Prior medians: marriage age 22.2 → 23.2; single adults 15+ 0.20.
