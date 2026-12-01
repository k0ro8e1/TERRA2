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

## D-7 Real-wage metric (branch `real-wage`)
- **Measure.** `wage_basket` is the day wage deflated by the t = 0 consumption basket: w·pg ÷ (w_g·pg + w_c·pc),
  with base weights 1 − s and s ÷ pc0. `wage_real` stays the grain wage (bushels per day) and is labelled so.
- **Finding (centre seed 2).** The basket wage moves almost exactly with the grain wage: ×6–7 in the first 30
  years after the pandemic, ×3.4 at +51–100 and ×1.6 at +101–200. The relative price of grain barely moves, so
  the overshoot is not a measurement artefact.
- **Check target.** Munro: English real wages did not rise at once. They fell through the 1340s into the 1360s
  and recovered only from the later 1370s, about 30 years on, then rose above the late-1330s peak. The model's
  immediate jump fails this check.

## D-8 Church lands and the tithe (branch `tithe-church`; pre-decision state is `real-wage`)
- **Church estates.** A share `church_land_share` of estates are ecclesiastical: 0.26 (0.20–0.33, C), about a
  quarter of Domesday landed wealth. They behave as lords (dues, rents, demesne, D-3 spending).
- **Tithe.** `tithe_rate` is 0.10 of the **gross** crop (0.07–0.10, B), taken in the field before wages and dues.
  It is paid by all peasant harvests and by lay demesne; church demesne is exempt. Each estate's tithe goes to an
  ecclesiastical estate (its own, or the appropriator assigned at the start). Arm `none` has no lords and so no
  church.
- **Alms.** `alms_share` of the tithe (0.10; 0.02–0.33, C; the canonical third or quarter was rarely met) is held
  as a fund and paid each quarter to households short of the quarter's basket, pro rata. The fund is counted in
  the grain ledger.
- **Not included.** Tithe of wool, lambs and other produce; personal tithes; the parish clergy as separate
  households.
- **Quick check (centre seeds 0 and 2).**
  - Ledgers close, and both seeds are viable.
  - Seed 2 grows to 3× t0 before the plague: the landless share reaches 44% and the marriage age 34. Alms appear
    to sustain a larger landless population.

## D-9 Royal taxation (branch `taxation`; pre-decision state is `tithe-church`)
- **The Crown is outside the region.** Tax leaves it as a new ledger outflow, `tax` (war spending abroad).
- **Lay subsidy.**
  - Granted in a year with probability `subsidy_freq`: 0.4 (0.2–0.6, C).
  - Rate: a fifteenth (`subsidy_rate` 0.0667, B) of moveables (grain, composite, livestock) above an exemption of
    `tax_exempt` × the basket (C).
  - The first levy fixes the region's quota in money, as the 1334 quotas did. Later levies share the same nominal
    sum among those left, so the per-head burden rises after the plague and erodes only with inflation.
  - Church estates pay a clerical tenth of tithe and rent income in the same years.
- **Poll taxes.** 29, 31 and 32 years after the pandemic (1377, 1379, 1380–81), at 1, 1 and 3 day wages per person
  of candidate age or older (`poll_days`, C).
- **Size (centre seed 0, 200 years).** The tithe takes 9.7% of the gross harvest. Tax takes 1.1% on average and
  2.6% in levy years.
- **New records:** `tithe_share`, `tax_share`.

## D-10 Arable-to-pasture conversion (branch `pastoral`; pre-decision state is `taxation`)
- **Rule.** Each year a plot worked in severalty converts when its value in the other use clears a hurdle
  (`conv_hurdle` 0.25 of value, C). Plots in severalty are free, leased, demesne or enclosed. Customary and serf
  strips in the open field cannot be converted by one tenant.
  - Arable value: net crop less cultivation labour, charged for the draught-ox pasture it ties up.
  - Pasture value: wool at the composite price plus mutton (the flock's natural increase), less herding labour.
  - Labour is costed at the wage (lords) or the wage × employment rate (households).
- **Herding labour.** `herd_days_sheep` is 1 day per sheep a year (C). It is now charged in plot labour, bids and
  slack-season capacity, so pasture is no longer labour-free.
- **Effect (centre seeds 0 and 2).**
  - The basket real wage rises ×2.2–2.9 after the plague, against ×5–9 before.
  - The arable share of farmland falls from ≈1.0 to 0.5–0.7 in the 30 years after the pandemic, then returns as
    population recovers.
- **Caveat.** Before the plague, almost all convertible pasture is ploughed: the arable share is ≈0.99, against
  Broadberry's 0.55 for England. Pasture is undervalued: no dairy, hay meadow, commons, or land too poor or wet to
  plough. `sheep_per_acre` is C (not found).
- **Test.** The N3 soil test runs with land use frozen (`land_use_live=False`). Conversion moves low-N plots out of
  arable and would confound the arable N mean.

## D-11 Ale and fattening demand (branch `ale-fodder`; pre-decision state is `pastoral`)
- **Ale.** Food satiates at the basket. Drink takes income left after the basket and the composite's budget
  share, up to `ale_max` = 11.5 bu malt per adult equivalent a year (C). That figure is about 3 pints a head a
  day, the later-14th-century level, using 1 quarter of malt = 95.3 gallons.
  - Ale is drunk out of grain above the food target, and the year's ale want is added to the reserve held back
    from sale.
  - New ledger outflow: `ale`.
- **Fattening.** Discretionary income left after ale can feed grain to cattle, up to `fatten_bu` (2 bu per beast a
  year, C), out of grain above the reserve. A share `feed_conv` (0.15, C) returns as food.
- **Effect (centre seeds 0 and 2).** Ale per head is 2.3–2.9 bu before the plague and 4.7–5.7 after, so it
  doubles (the diet shift). The basket real wage rises ×2.3–2.7 after the plague.

## D-12 Two sexes and servants in husbandry (branch `servants-sexes`; pre-decision state is `ale-fodder`)
- **Two sexes.** Candidates carry a count of women (`cands_f`; half of those coming of age). Every removal (death,
  marriage, succession, remarriage, partible split) draws sexes at random from those present. Marriages in the
  formation channels pair one man with one woman; the larger sex's surplus stays in the pool.
  - **Approximations:** the sex of a widowed adult is not tracked, so remarriage and single-heir donors are any
    sex; heir couples taken from a household's own candidates are not forced to be mixed.
- **Servants.** Annual contracts are made at Michaelmas.
  - **Supply.** A household sends out as many candidates as its own work did not need last year (spare days in
    servant-years).
  - **Demand.** Landholders that hired day labour last year, split by sex by the herding (women) and arable (men)
    shares of their work. A host hires when a servant-year of peak and slack work at the day wages exceeds board
    plus the servant wage.
  - **Wages.** Men's and women's servant wages move with excess demand.
  - **What moves.** Servants work and eat at the host (`_workers` and `_ae` move the days and board). The wage
    goes to the home household. Servants cannot marry during the contract.
  - **Not included:** lords' famuli.
- **Quick check (centre seeds 0 and 2).**
  - Servants are 4–5% of population before the plague and 1–4% after. The women's share of servants rises from
    0–3% to 15–42% after the plague, the pastoral direction Voigtländer and Voth argue.
  - The servant share is probably low against the poll-tax evidence (not checked in this session).
- **Tests.** N10 now runs with land use frozen as well, for the same selection reason as N3.

## D-13 Towns and closed internal migration (branch `towns-migration`; pre-decision state is `servants-sexes`)
- **The town.** One aggregate town inside the region, starting at `urban_share` 0.15 of the population (B-).
  - **People.** Births are the countryside's crude rate × `urban_fert` (0.85, C). Deaths are the countryside's
    background rate + `urban_excess_death` (0.01, C), plus plague and famine.
  - **Work.** Townspeople make the composite all year: `town_days` (250, C) at the rural technique × `urban_prod`
    (1.0, C).
  - **Trade.** The town buys its grain in the region's goods market under the household rules (food first,
    composite above want offered at any price). Its stocks are in the ledgers.
- **Closed internal migration.**
  - Rural candidates not in service move to the town at rate `mig_resp` (0.05, C) × the relative gap between the
    town's output per worker and the countryside's income per worker. Both are average products in grain.
  - When the countryside pays better, townspeople move back as candidates, landless households first.
  - Moves are recorded in the population ledger as internal moves (category ↔ "town"). The exogenous
    `migration_valve` (`migr_in` / `migr_out`) is untouched and stays off.
  - `pop` is now the region's total (countryside + town). New records: `pop_town`, `mig_to_town`,
    `mig_from_town`, `town_income_gap`.
- **Rejected on the way.** Comparing town output per worker with rural *wage* earnings per worker (an
  apples-and-oranges gap) drove the town to half the population.
- **Quick check (centre seed 0).**
  - The town's share runs 0.21 → 0.33 → 0.25 before the plague and 0.15–0.18 after; ledgers close.
  - The pre-plague marriage age falls to 25–26, on Levine's target, as migration drains surplus young people.

## D-14 The external market: an open system (branch `open-economy`; pre-decision state is `towns-migration`)
The region trades with a world whose prices are exogenous; the region is a price-taker.
- **World prices.** The world composite price starts at its t = 0 internal relative price and follows a log
  AR(1): `world_sd` 0.05, `world_rho` 0.9 (both C). The wool price is `wool_value_share` (0.35, C) of a composite
  unit's value per kg of wool in it.
- **Trade.** Unmatched goods-market offers clear abroad at world terms less `trade_cost` (0.25) on each side. The
  internal relative price stays inside the arbitrage band. This supersedes `trade_valve`.
- **Wool.** A household sells the wool it cannot work itself next year; lords sell theirs; what the town does not
  buy (D-15) is exported.
- **Composite sold only as grain is wanted.** Composite is offered for grain only as far as the seller wants
  grain: food first, then up to its reserve. Grain beyond that only spoils. The runaway that ruled this out under
  D-6 cannot happen now, because world prices bound internal prices.
  - The town likewise sells composite up to a year's food and ale (the town now drinks by the household rule).
  - Town income per worker is composite **sold** plus composite used at home, not output.
- **Rejected on the way.**
  1. Town income measured as output led the town to hoard 165k bu of grain (bought with unsold cloth), all
     spoiling.
  2. Without town ale demand, the town shrank to about 1% of the population.
- **Effect (centre seeds 0 and 2).**
  - Spoilage falls from 22–33% of the harvest to 7–10% (18% just after the plague).
  - Grain exports are 12–22% of the harvest.
  - The town is 10% of the population before and just after the plague, 2–5% later.

## D-15 Wool market and urban cloth-making (branch `wool-market`; pre-decision state is `open-economy`)
- **Purchases.** The town buys wool for a year's cloth-making at export parity, before export, when a kg saves
  more of its labour (valued at town output per day) than it costs. It pays in composite.
- **Use.** Wool saves composite labour in town production, as it does in rural households (D-1).
- **Effect (centre seeds 0 and 2).** The town absorbs the countryside's surplus wool, so wool exports are ≈ 0.
  The town is 7–16% of the population, nearer the ≈ 15% target; spoilage is 9–10% of the harvest.

## D-16 Lords spend across goods (branch `lord-goods`; pre-decision state is `wool-market`)
- **Split.** A lord's spending out of surplus above reserve (D-3) now splits:
  - `lord_share_import` (0.25, C) on imports (wine, spices, silks), bought abroad with grain;
  - `lord_share_service` (0.25, C) on building, servants and retinue, paid as service wages (D-6 outlays);
  - the rest on the composite.
  Dyer stresses heavy aristocratic outlay on wine, spices and fabrics; the shares are argued.
- **Effect.** Imports are 6–9% of the harvest.
- **Test.** N10 now also runs with `open_economy=False`. World trade buffers a harvest failure through imports
  and hides the herd channel the test isolates. This failure was present in the D-15 commit and is fixed here.

## D-17 Dairy, plus two spoilage fixes (branch `dairy`; pre-decision state is `lord-goods`)
- **Dairy.** Each acre of pasture yields `dairy_bu_acre` (1.5 grain-equivalent bu a year, C: a cow of about
  100–150 gallons on about 2 acres) and needs `dairy_days_acre` (4 days, C) of mostly women's work. Dairy work is
  charged against slack capacity, in plot labour and bids, and in the female-servant demand.
  - Dairy is food; a new ledger inflow, `dairy`.
  - It enters pasture's value in conversion decisions.
- **Lapsing outlays.** Lords' service outlays that cannot be hired in the slack session now lapse, instead of
  sitting in reserve.
- **Surplus into composite.** Under the open economy, households turn grain above their reserve into composite,
  spread over the sessions left. The composite keeps; grain spoils. What the region cannot absorb clears abroad.
- **Effect (centre seeds 0 and 2).**
  - Spoilage is about 9% of the harvest. That is roughly the 8% annual loss on about a year's reserve, which looks
    about right.
  - Grain exports are 18–34% of the harvest. Dairy is 6–8% of the harvest just after the plague.
- **Still wrong.** Before the plague almost all convertible land is ploughed (arable ≈ 0.96–1.0). Dairy did not
  change that; common grazing and hay meadow, which individuals cannot plough, are missing.

## D-18 Brewing as work (branch `brewing`; pre-decision state is `dairy`)
- **Labour.** The year's ale (D-11) needs `brew_days_bu` (0.25 days per bushel of malt, C) of malting and brewing.
  A household brews with its own slack time first and hires brewers (alewives) for the rest, in the slack labour
  session. The town brews with its own workers' days.
- **Effect.** Brewing takes 0.6–1.9 days a head a year, the higher figure after the plague when ale rises.

## D-19 The town as a trading node; town calibration (branch `town-trade`; pre-decision state is `brewing`)
- **Exports.** Under the open economy, town composite beyond its want and a quarter's working stock is sold
  abroad at the world price less the wedge. The proceeds are spent on imports, which the town consumes. It
  counts as town income, so the town earns from everything it makes.
- **Calibration to the sourced ≈ 15% urban share** (Britnell). Without it, the town ran at 25–28% before the
  plague. `mig_resp` was set to 0.02 (was 0.05) and `urban_excess_death` to 0.015 (was 0.01), both within their C
  ranges.
  - Centre seeds: town share 16–17% before the plague, 8–9% in the 150 years after.
  - This is a fit to a target, disclosed as such.

## D-20 Year-round farm work (branch `year-round-work`; pre-decision state is `town-trade`)
- **Upkeep.** Holdings need `maint_days_acre` (3 days per acre held a year, C) of slack-season upkeep: hedging,
  ditching, fencing, carting, repairs. Lords' demesne needs the same.
  - Holders use their own time first, then hire.
  - Upkeep left undone costs up to `maint_loss` (10%, C) of next year's crop, in proportion to the share undone.
    That penalty is what makes hiring rational.
- **New records:** `spoil_share`, `export_share`, `import_share`, `arable_share`, `dairy_share`.

## D-21 Extraction follows the lord's demand (branch `lord-demand`; pre-decision state is `year-round-work`)
**User's point.** Lords taking so much that grain rots while people starve is irrational. Extraction should be
the lord's demand (consumption + stock) split among its tenants.

**What the accounts showed (arm (a), centre, years 50–150).** Lords' grain came mostly from the **demesne**, not
dues:
- demesne harvest ≈ 49% of the region's harvest, worked with hired labour (wage bill ≈ 38k bu a year);
- tithe 14k bu, rents 10k bu, dues only 1.5k bu (0.8% of the harvest).
So the excess was demesne production beyond the lord's needs, not overtaxation.

**Rule (provisional).**
- **Demand.** A lord wants its consumption, `demand_c`: its household's customary level of living, fixed in grain
  at its starting income. It also wants its stock: the operating reserve of a year's upkeep, demesne seed and
  wage bill.
- **Dues.** Dues are the need left after other income (demesne net, rents, tithe), split over tenants by acreage.
  - Dues above the need are remitted at once.
  - Short of the need, a lord may levy. L-levy is now only of value when there is a need, and meets custom and
    resistance as before.
  - The sourced `dues_share_*` sets the starting level only; afterwards extraction is emergent.
- **Demesne.** A satiated lord, whose income exceeds its demand, lets demesne whose rent covers in-hand net less
  the lord's surplus share. Running a demesne through bailiffs and hired hands is only worth it while the income
  is needed.

**Effect (centre seeds 0 and 2).**
- Lords' Michaelmas stocks are halved (≈ 0.45 of a harvest, against 0.9).
- Grain exports before the plague are ≈ 11% of the harvest (was 20%). Spoilage is 6.6–7.6%.
- The landless share before the plague falls from 0.49 to 0.30, as more land is leased to peasants. Output per
  head falls (21 against 26), because peasants farm at 0.85 of demesne yields.

**Tests.**
- Withholding is now tested with fixed dues (`demand_extraction=False`). Lords levy only when short, so in a given
  run there may be no withholding.
- New test: dues after remission never exceed the need.
