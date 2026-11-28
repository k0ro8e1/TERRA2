# Second independent review of `terra_stage1a_spec.md` (v1.1)

Scope: read-only. First review = RV (`stage1a_spec_review.md`); "F-n" = its numbered hidden-assumption finding, "Fix-n" = its ranked fix. Quotes ≤15 words. Benchmark note: numpy 2.5.3, 2 cores, no numba.

## Verdict

**PASS WITH ISSUES.** v1.1 closes most of RV's structural defects (circular classifier, H2 formula, orphans #14/#30/#31, scale-free F_l, null N-1). Bundles 1a.1-1a.2 can start. Bundles 1a.3-1a.5 should wait for four fixes: (1) arm (0) makes H1's first clause a tautology; (2) the 50% competitive-land clause may be arithmetically unreachable in the English-type corner as written; (3) the budget/price/wage circularity; (4) the effective-count ceiling, which is probably unmeetable. §5 still says "Numba is used", which is impossible here.

## Fix verification table

| RV item | Status | Evidence / residue |
|---|---|---|
| Fix-1 / F-1 take-off without κ | **Fixed; new problems** | §4: "κ is *reported* but is **not part of the classifier**". New: arm (0) is a hard zero on the land clause; reachability of 50%/25% (see New problems N1, N2). |
| Fix-2 orphans #14, #30, #31 | **Partly fixed; new orphans** | #14 → θ_χ (§1.4 "When χ_l < θ_χ"), #30 → c_C in P_bind, #31 removed. But #4 "E2 draw-down feedback" and #6 ε_2 have no mechanism in §1. #33 is fr in §3.1 but "(ev)" in §1.3. |
| Fix-2 effective-count rule | **Stated, but creates a new problem** | §3: ceiling applies to fr + wide ev + moving struct; see N9. |
| Fix-2 hidden constants | **Partly fixed** | struct class added; but many struct entries are "—" (no value), and H-thresholds are still bare (Parameter recount). |
| Fix-3 / F-4 market, budget, credit | **Partly fixed; new circularity** | §1.6 "budget is the UA value of what it sells this quarter" and §1.10 price order; see N3. |
| Fix-4 / F-14 nulls, κ_min, p_c scalar | **Fixed with residue** | p_c local (§1.7), N-1 permutes triples, N-2 used by H7, a0_min. Residue: landless have no plots (N5); a0_min cannot be a constant (N6); N-1 preserves marginals (N7). |
| Fix-5 H2 formula, arm (d), margins | **Fixed; H2(i) now near-tautological** | I formula correct; margin = "paired CRN difference with a 95% bootstrap CI"; arm (d) uses live κ. See H2 below. |
| Fix-6 H10 source, H9 fail rule, done-criteria, ceiling diagnostic, idle-time N4 | **Mostly fixed; H10 not fixed** | H9 "Fails if it peaks at or after"; criteria "H1-H9 and H11"; ceiling and N4 idle-time present. H10: §1.1 still "about 9,500 persons" = 4.75/household, equal to the Laslett target. |
| Fix-7 / F-12 mapping, withholding, flight, L-ranking, L-buy price | **Partly fixed** | withholding (§1.11), flight, "one option per year", L-buy price defined. Still missing: villein→{serf, customary} map, L-col net yield ("—"), L-buy net yield (NPV zero as written), custom rule, H for arbitrary fixity (§1.7 gives it H_her, same as fixed cens). |
| Fix-8 / F-2 prior widths, viability | **Fixed** (F-10 also) | "±50% around a centre set in Bundle 1a.1"; ×0.5/×2 report; "Rates are reported both unconditionally and conditional on viability". Centre-setting is discretionary but pre-registered. |
| Fix-9 draft-3 amendments / §7 | **Fixed** | §7 splits user decisions from spec decisions; D3 §4.2 and §11/§13 carry amendment notes. |
| Fix-10 / F-7 struct class | **Partly fixed** | class exists; list incomplete and padded (Parameter recount). |
| F-3 H10 by construction | **Not fixed** | see above and H10 below. |
| F-5 rent not responsive | **Fixed** | "winner pays the *second-highest* bid". Weak when bidders are homogeneous or capped at 10 (N8). |
| F-6 H8 arithmetic | **Partly fixed** | storage dampening added, but is itself arithmetic (N12). |
| F-8 start-up values | **Partly fixed** | π_t not calendar-timed, enclosure year drawn, lords scale with N. Still one village (S_v region-wide), C_l constant, plot count 6,000 not scaled for 4N. |
| F-9 scale-free F_l | **Fixed** | "measured **per tenant**"; P_enf = F_l/(F_l + r0·S_v). r0 has no value or units ("—"). |
| F-11 κ_min | **Fixed in form** | "overriding a0 to a0_min"; value undefined (N6). |
| F-13 ev omissions | **Mostly fixed** | S_v(0), C_l, θ_a, plot area, dues magnitudes added. Still missing: F_l(0), lord maintenance, enclosure-year prior, wage adjustment speed. |
| Coverage: B2p, B6o unused | **Fixed** | E-BP, E-OP ("reported, not counted"). |
| Coverage: PC switch-off | **Fixed** | "equalise tenure, demesne and fixity". |
| Coverage: OC count, D3 "ceiling" | **Fixed** | in Diagnostics. |
| Corner claim | **Fixed** | "Corners differ in tenure structure, dues type and inheritance". |
| L3 land valuation (guess 14) | **Partly fixed; new problem** | see N11. |

## New problems

### High

**N1. Arm (0) is not a counterfactual; it hard-wires "no take-off".** §1.8 arm (0): "Lords may not convert at succession... χ_l selection rule is off. Arrears plots return to customary tenure." Negotiated leases are "customary conversion at historic dues", so no competitive lease can exist in (0). Since take-off requires "competitive leases hold ≥ 50% of farmland", (0) ≡ 0 for every draw. KG-0 [U] says the same. Consequences: H1's first clause ("(a) > (0), with the CI excluding 0") is true whenever (a) > 0, so H1 is decided only by the N-1 clause. H2's interaction I and H4's switch-off inherit the same zero baseline. Fix: keep arm (0) as a [U] unit check only. Add a real counterfactual arm: conversion rule on, but lords' conversion made independent of bidder presence and selection random (N-2-style), or a (0') arm where conversion is on but κ is clamped to κ_min. Report H1 against N-1 and (0') and say plainly that (0) is a unit test.

**N2. The 50% land and 25% wage clauses may be unreachable by rule, not by dynamics.** (i) English-type corner: demesne ≈33%, customary ≈33%, free ≈33% (§3.4). Route (a) converts customary plots with "arbitrary" fixity (§1.5) and places "vacant and newly converted plots" on competitive leases (§1.4). Nothing says demesne is ever leased out, or that free-holdings convert, so the supply of competitive land is ≤ customary share + arrears exits (≈33% + vacancies). The classifier counts "farmland (demesne included)". H4's English-type > 30% may be fixed by arithmetic, in either direction, depending on an unstated demesne rule. (ii) Wage labour: demand arises only when "planned sub-window labour exceeds their own labour-days" (§1.10); leases are per plot with "bids = φ × expected net product" and no stated route for a winner to hold several plots, so hired labour exists mainly on demesne. Labour-day denominator (agricultural only? includes second-good work?) is undefined. Fix: state whether demesne can be put to competitive lease (L-improve versus lease-out) and add a "reachability" unit check: in a hand-constructed world with all customary plots converted and bidders available, the classifier must fire. Define the labour-day denominator.

**N3. Budget, price and wage rules are circular or incomplete.** §1.10: demand is "within budget (the value of their sales this session)", but step 2 sets p_t after demand is stated "at the current price" and step 3 trades "at p_t". The sales value that sets the budget depends on p_t, which depends on D, which depends on the budget. Also: landless households have no sales, so a pure wage-earner has budget 0 unless wage receipts count as sales (not stated); who pays wages, in what, and when (employers have no money, §1.6) is unspecified; nominal dues in UA "booked as revaluation" but the settlement route is not stated (are they converted to grain at p_t?). The pro-rata rationing and the ±c_max clip then constrain H8's measured elasticity. Fix: define budget at p_{t−1}; say wage receipts and rent receipts count as session sales; settle UA dues as grain-equivalent at p_t; give the wage the same fixed-point structure with its own speed (or say it shares λ_p).

**N9. The effective-count ceiling is almost certainly unmeetable and is checked after the single look.** §3: effective count = fr + ev spanning > ×2 + struct that "moves any [H] verdict". With 33 fr (35 HH), about 60 ev (many span > ×2: plague severity, weather, π_t drift, s_enc, dues, lease terms, frontier stock) and about 20 struct, of which the take-off thresholds, H4 cut-offs and viability floor move verdicts by definition, the effective count will exceed 40. The sweep is run after freeze (1a.5), so a breach is discovered with no retuning allowed. The ceiling in D3 §12 is "≤ 40 fr (ev listed separately)". Fix: keep the ceiling on fr (as D3 §12), and report the effective count as a diagnostic computed from a pre-freeze screening run; or declare which threshold struct are excluded from the effective count because they define the pattern.

### Medium

**N4. Bidder pool, geography and the "<2 bidders" fallback are undefined.** §1.9 "Bids come from households drawn as competitive this decision"; §5 "at most 10 bidders per plot". Which households can bid on which plot (anyone? within a radius?). What happens to a converted plot with fewer than two bidders (stays vacant, reverts to customary, negotiated lease?). Whether the lord's conversion decision at succession depends on bidder presence: §1.5 conversion if "his weight ≥ θ_rev" and the weights are status constants (1.0 / 0.5), so θ_rev is a status gate, not a market response. Then (a) converts at every succession, and take-off depends on the fallback rule. Fix: define all three; make conversion conditional on expected competitive rent > dues.

**N5. Local p_c is undefined for landless households.** §1.7: "within lattice radius r_p of household i's plots". Landless households (the main bidder pool and the wage supply) have no plots. Also the geography of lord estates on the lattice (contiguous? dispersed?) and the household home location are unspecified. Fix: give every household a home cell (inherited by the child household from the parent), use it for p_c, and say how lords' tenants are located. Vectorise p_c with a box filter or summed-area table per year.

**N6. a0_min cannot be a constant.** §1.7: "set by overriding a0 to a0_min (struct), which gives every κ_i(0) < 0.05". With a1..a3 drawn per run and σ_i, d_i heterogeneous, a single constant cannot guarantee the bound. Fix: define a0_min per draw as logit(0.05) − max_i[a1(1−σ_i)+a2·p_c,i+a3·d_i], or drop "every" for "mean κ(0) < 0.05".

**N7. N-1 preserves the quantity that matters, so H1's second clause is low-powered.** The null permutes triples across households; marginal κ is unchanged. Bidders are drawn with probability κ_i, so the number of bidders per plot, which drives the "≥2 bidders" condition and the second-price rent, is unchanged in expectation. N-1 removes only sorting (who is where). Either H1 fails on its null for reasons unrelated to emergence, or it passes only through spatial correlation. Fix: state the expected effect size under N-1 and report the null's rate with its CI; add an N-1b that clamps κ at its mean.

**N8. Second-price rent with homogeneous bidders and a 10-bidder cap.** Rent = φ × second-highest net product. With similar households the order statistic barely moves with n, and the sample cap at 10 truncates the effect. H11's "rent rises several-fold" then rests on land scarcity (via expected net product), not competition. Fix: say rent is derived from the bidders' productivity dispersion and report the elasticity of rent to bidder count.

**N10. H5's group definitions mix ev and fr and are width-dependent.** Power group {S_v(0), g_s, δ_s, C_l prior, β_b, c_C} includes two ev priors; route group {a0-a3, θ_χ, θ_rev, φ} has 7 members to the power group's 6; Sobol indices of a binary take-off outcome need a stated estimator and sample size. Fix: equalise group sizes, state the estimator and CI, and say how ev priors enter the Sobol design.

**N11. L3 net-worth identity with partial land valuation.** "land is valued at capitalised competitive rent where any competitive lease exists in the lattice radius; elsewhere ... excluded". When the first lease appears, the valuation jumps. The identity "Σ net worth = Σ real assets" at tolerance 1e-9 needs the jump booked as a revaluation. Also the tolerance is absolute: sums of magnitude 10^6 carry float64 rounding near 1e-10 to 1e-9; use a relative tolerance or integer UA.

**N12. H8's dampening is arithmetic.** Storage release enters S ("Released stocks enter S in the next session"), so a larger S mechanically reduces (D−S)/S. Elasticity > 1 iff λ_p is large enough (the form is linear in the deficit per session; compounding over sessions gives convexity). H8 therefore tests λ_p (fr) and the c_max clip. Fix: pre-register the λ_p range for which H8 is expected to hold; report H8 as the diagnostic of that range, not as independent evidence.

**N13. H3 is close to a corollary of the κ formula and the prior widths.** With a1..a3 ≥ 0 and logistic κ, freezing σ removes the a1 term and freezing p_c removes the a2 term, so "≥ 50% / < 50%" depends on the relative prior centres of a1 and a2 (unsourced). Also p_c can rise only after bidders appear (which needs σ to fall or a3·d > 0), so freezing σ also blocks the p_c channel and the ordering follows from the loop. Counted at 0.5, which is fair; do not count it as emergence evidence.

**N14. H7 consolidation is mostly guaranteed by plague plus any allocation rule that favours capacity.** Vacant plots after plague are taken by survivors, so the share ≥ 1.8 h* rises in arm (0) too. The pattern compares (a) with N-2 only. Add arm (0) as a comparator ("rise larger under (a) than under (0)").

**N15. Wage-labour-dependent processes appear before the labour market exists.** η_w (landless formation) and the HH dismissal rule need wages and prices, but bundle 1a.2 is "No lords" and the market arrives in 1a.4. Specify a stub (exogenous wage and price series) for 1a.2 and a swap test for 1a.4.

### Low

- **N16.** Name clash: r_p is both the risk premium (fr, §1.7 reservation wage) and the lattice radius (struct, §3.2). Rename.
- **N17.** Stale struct entries: "H3 minimum rate 5%" is no longer used in H3; "bidder eligibility" and "market sessions per quarter" are not constants.
- **N18.** H_her applies to "customary or free, fixed or arbitrary" alike (§1.7), so tenure insecurity of English entry fines at will does not reach soil horizons. This removes Brenner's mechanism from N9 and from H4's soil channel; say so, or use a shorter H for arbitrary fixity.
- **N19.** H6's ±5 percentage-point equivalence with 400 draws: the standard error of a paired difference is up to about 0.035, so the CI half-width (about 0.07 in the worst case) can exceed 5 points by sampling noise. State the power or widen the tolerance. "κ-relevant channels open/closed" is not defined (is "closed" arm (0)? then both cells are 0 by N1).
- **N20.** "Lords per 100 households = 1" plus "6,000 plots" with the 4N check using 80 lords: plot count at 4N not stated.

## Specific questions asked

- **Outcome-based classifier**: fixes F-1 but see N1/N2 (arm (0) zero; reachability).
- **Routes as conversion channels, κ always live**: sound as a design, but then "H-1a: market compulsion emerges from non-market rules" is tested only through bidder supply (N4). The lord's conversion is rule-driven (N4), so the emergent part is the response of κ to σ, p_c and d.
- **Local p_c on a lattice**: fixes F-14, but landless homes (N5).
- **Second-price rent**: N8. **Budget rule**: N3.
- **Struct class**: N9, N17. **Effective count**: N9.
- **H2**: (i) is near-tautological: in arm (d) alone, route (a) is off and customary plots stay customary, so the non-dispossessed subset has ≈ 0 take-off; "(a)+(d) subset > (d) subset" then reduces to H1 on the subset. (ii) I > 0 is a pre-registered sign with a mechanism, so it can fail, but the stated rationale is only one of two candidate signs (a congestion effect would give I < 0). If s_enc < 50% of farmland, (d) alone cannot reach the land clause by construction.
- **H3 mediator**: N13. **H5 groups**: N10. **H6 tolerance**: N19. **H7 relative holdings with N-2**: N14: the "no rise under N-2" clause holds nearly by construction (random winners redistribute), and "relative to h*" is scale-free but mean quality is undefined at the time of measurement. **H8 storage dampening**: N12.
- **H10 Laslett**: still baked in at t = 0 (§1.1 "about 9,500 persons" in 2,000 households = 4.75). The sentence "initial household size is drawn from a prior set **without** reference to Laslett" contradicts it. Laslett and the Levine schedules are the same English-demography literature, so independence is weak, and "peasant-dominated phase" is undefined. Band 4.4-5.1 can fail only if household formation drifts; run it as [H] but count 0.5.
- **H11 rent/wage**: Not independent. (i) Conditional on "take-off episodes", so it is vacuous when H1/H4 fail. (ii) A rising rent/wage ratio under population pressure is the Malthusian phase of F1 ("rent and grain price up, real wage down"), which is a [T] target. (iii) Starting from zero competitive rent, the ratio is undefined or infinite; "several-fold" has no number or base period; the French-type "comparable rise" has no threshold. Count 0.5 at most, which makes the independent count 8.0 rather than 8.5, exactly at the ≥ 8 floor with no slack; H4's English clause is also the same quantity as H1's (a) rate (arm for H4 not stated).

## Remaining implementation guesses

Blocking marks: B = blocks that bundle; N = non-blocking (decision can be made at coding time and logged).

1. **(B 1a.4)** Budget valuation price; whether wage and rent receipts count as sales; wage payment timing; dues settlement in UA (N3).
2. **(B 1a.4)** Bidder eligibility and geography; fallback with <2 bidders; whether conversion depends on bidder presence; lease expiry and re-auction rule (incumbent preference?); how a winner holds several plots (consolidation) and the labour that limits it (N2, N4).
3. **(B 1a.4)** Home cell for landless households; lord estate layout on the lattice (N5).
4. **(B 1a.4)** Frequency of the κ draw ("each decision"): per quarter, per sub-window, per decision type; persistence within a quarter. Lexical rules plus per-decision flipping can make one household bid as competitive and pay dues as coerced in the same quarter.
5. **(B 1a.3)** Villein → {serf, customary} mapping; H for "arbitrary" fixity (N18); the custom rule ("The rule is structural" says nothing); dues magnitudes by status; arrears accrual and θ_a use; lords' initial F_l, maintenance and income accounting.
6. **(B 1a.3)** Withholding unit: is the S_v draw per tenant, per estate, or once per region per year? The scalar S_v is region-wide, so the first would make "collective" trivial and the last would synchronise all estates. P_bind: what binding does (which status, which plot, how long).
7. **(B 1a.3)** Net yields of L-col ("—"), L-buy (NPV zero at ρ_l as written), L-improve ("only if worked by κ-competitive labour") are not computable; lord's budget, "can afford".
8. **(B 1a.4)** Enclosure: which plots (random, contiguous, by lord), what happens to holders and their herds and stock, year-prior range; s_enc relative to the 50% threshold.
9. **(B 1a.5)** Classifier details: demesne in hand versus leased; the labour-day denominator; "sustained for 50 years" (consecutive years? rolling?); "non-dispossessed subset" when plots change hands later; "halted" when only one threshold dips.
10. **(B 1a.5)** H3: "mean rise in κ by year 300"; H6: channel closure; H7: h* time and quality; H8: how the harvest deficit is induced and "stocks below median"; H9: "subdivision peak"; H11: base period, "take-off episode", "comparable".
11. **(B 1a.5)** Sobol design for a binary outcome (estimator, N, CI); the random-group null; how ev priors (S_v(0), C_l) are sampled.
12. **(B 1a.2)** Stub for wage and price in 1a.2 (N15); form of niche-limited formation (rate ∝ vacant niches^η_n?); what counts as a niche when no tenure exists yet; plague and famine mortality link to "harvest shortfall against the basket".
13. **(N)** σ_i "lagged fixed point": fixed point of what, and how often; d_i for landless; "expected net product" formula (own-labour only? hired labour included?).
14. **(N)** Wage adjustment speed ("follows the same partial-adjustment rule": λ_p or a separate constant?).
15. **(N, 1a.6)** HH marriage matching, age at marriage, the "parish brake" mentioned in D3 §4.1.5 and dropped from the spec; service matching.
16. **(N)** Event-log schema and run output format.

## Parameter recount

**§3.1 lists 33 fr.** Cross-checking against §1 text:

- Present in text as fr and in §3.1: K_N, π_w, η_n, η_w, p0, p1, colonisation cost scale, ρ_l, levy/coercion efficiency, θ_χ, c_C, β_b, θ_rev, a0-a3, δ_h, θ_h, c_m, θ_o, r_p, p_u, c_e, δ_s, g_s, f0, φ, λ_p = 29.
- In §3.1 but not tagged fr (or without mechanism) in §1: #3 second-good labour coefficient (composite implied, untagged); **#4 "E2 draw-down feedback" (no mechanism in §1)**; **#6 ε_2 (no mechanism; §1.10 demand has no elasticity)**; #33 partible share (§1.3 says "(ev)" by corner). So 2 orphans remain, and #33 is in the wrong class.
- Effective mechanism-backed fr: about 30-31 (core), 32-33 (HH).
- **Unregistered constants in §1 or §4:** wage adjustment speed (if distinct from λ_p); F_l(0) and lord maintenance level; enclosure-year prior (not in the ev list; only s_enc is); the 10-bidder cap and the "≥ 2 bidders" rule; H7's 1.8 h* and "more than half"; H10's 4.4-5.1 band; H6's ±5 points; H8's 10% and "median"; H3's 50%/50% and year 300; H11's "several-fold" and 250 years; bootstrap level; "lag" of σ.
- **Struct entries with no value ("—"):** r_p radius, r0, w*, hunger shortening h_s, a0_min, dues-step size, s_min, c_max, plus "bidder eligibility" and "market sessions" which are not constants. That is 8 constants whose values must be set before sweeps; N6 shows a0_min is not a constant at all.
- **Naming:** r_p collision (N16).
- **ev**: "about 60 values"; the >×2 test is not applied to any of them yet, so the effective count cannot be computed (N9).

Net: fr ≈ 31 (core) / 33 (HH), plus about 12-20 struct and an unknown number of wide ev; effective count likely 55-75, well over 40.

## Falsifiability

| Pattern | Can fail? | Comment |
|---|---|---|
| H1 | Only via N-1 | first clause tautological (N1); second clause low-powered (N7) |
| H2 | (ii) yes; (i) near-trivial | see above |
| H3 | Yes, but near-corollary | N13 |
| H4 | Yes | arithmetic reachability of >30% for English-type unknown (N2); arm unstated |
| H5 | Yes | group size and width dependent (N10) |
| H6 | Yes (cycle clause); take-off clause trivially passes if both ≈ 0 | N19 |
| H7 | Yes | consolidation under N-2 near-guaranteed absent; (a) vs (0) missing (N14) |
| H8 | Yes | but tests λ_p and c_max (N12): [U]-in-disguise in part |
| H9 | Yes in form | finite frontier makes "peaks before subdivision peak" nearly arithmetic; [U] in disguise |
| H10 | Yes | but 4.75 is the initial condition (§1.1); weakly independent |
| H11 | Yes | conditional on take-off; overlaps F1 and H1/H4; no number |

Remaining [U]-in-disguise: H1 clause 1 (equals KG-0), H2(i), H8 dampening, H9, H10's initial condition, H3's ordering.
Independent count: H1, H2, H4, H5, H6, H7 = 6, plus 0.5 each for H3, H8, H9, H11 = 8.0 (spec: 8.5). If H2(i) and H1 are treated as one, 7.5, below the floor of 8. Report the count with and without H11.

## Feasibility under numpy

I timed a small benchmark: on 6,000-element float arrays, a 6-op block (multiply, where, fancy index, bincount, cumsum, sum) cost about 25 µs, so about 4-5 µs per numpy call. For 4,800 quarters, 240 calls per quarter took about 6 s. Per-run time is therefore about 25 s per 1,000 numpy calls per quarter at N = 2,000 plots and households ~6,000. Households may grow severalfold in the Malthusian cycle (arrays of 10-20k raise per-call cost 2-4×).

Assessment:
- **1a-core: feasible** if the whole quarterly step is held to about 1,500 numpy calls or fewer, with no Python loop over households or plots. Estimated 40-100 s. The ≤ 2 min budget is plausible but not comfortable; the ledger checks every quarter and the event log are the usual overrun.
- **1a-HH: feasible but tight.** Person arrays reach 30-50k; annual vital events and service matching are fine (`bincount`, sort); annual steps keep it near 1.3-2× core. Budget up to about 2 min only if demography runs annually and persons are handled in bulk.
- The ensemble is more of a problem than a single run. 300 CPU-hours plus 150 screening on 2 cores is about 225 h wall clock. A rough run count (4 arms × 2 corners × 200, nulls, H3 ×3 conditions, H4 ×3 widths, H6 1,600 at 1,200 years, H5 Sobol, ~20 struct sweeps × 2 × 200, 4N) is 15-20k runs; at an average of 1-2 min that is 250-600 CPU-hours. Screen with 100 draws and cut struct sweeps to the ones that plausibly move verdicts (the pre-freeze screen).

Design choices that keep it feasible:
1. **Remove numba from §5 and done-criterion 3.** Say "numpy only; vectorised".
2. **Two clocks.** Quarterly for the call market, labour sessions and dues settlement; annual for everything slow (soil N update, herd, demography, κ and σ update, lord options, p_c, enclosure, lease expiry). Sub-windows only in Q2/Q3 for labour and plough-days, as array axes, not loops.
3. **p_c** by summed-area table or `scipy`-free box filter on the 78×78 lattice once per year.
4. **Bidding:** draw K ≤ 10 bidders per offered plot with one `rng.integers` call on the pool of competitive households; take the top two per row with `np.partition`. Plots offered per year are well below 200.
5. **Market:** one sorted pass per session; pro-rata rationing is a vector ratio; no per-household loops.
6. **Rule sets:** compute competitive/coerced/subsistence masks, then evaluate each plan formula on its mask. Draw all random numbers for the year in a few batch calls.
7. **Ledgers:** relative tolerance; compute the six identities from a handful of reductions per quarter; accumulate the event log in preallocated arrays.
8. **Persons (HH):** structure-of-arrays with household index; household size by `bincount`; no per-person Python objects.
9. **Compile cost** is not an issue without numba; delete "JIT excluded".
10. **Budget policy:** a two-tier time check (screening runs at 600 years, N = 1,000, 100 draws) and state the CPU-hour budget per experiment.

## Ranked fixes

1. Replace arm (0) as the H1 baseline with a real counterfactual, and label (0) a unit test; rewrite H1's pass rule (N1).
2. Add the reachability rule: say whether demesne and free holdings can enter competitive leases, define the labour-day denominator, and add a classifier unit test on a constructed world (N2).
3. Close the market circularity: budget at p_{t−1}, wage and rent receipts as sales, UA settlement rule, wage speed (N3, guess 1).
4. Define bidder eligibility, the <2-bidder fallback, lease expiry and multi-plot holdings; make conversion depend on expected competitive rent, not status alone (N4).
5. Give landless households a home cell and lords an estate layout; fix p_c for them (N5).
6. Put the ceiling on fr (as D3 §12), compute the effective count in the pre-freeze screen, remove orphans #4 and #6, fix #33's class, fill struct values, rename r_p, add unregistered thresholds (N9, N16, N17, Parameter recount).
7. Fix H10: remove the 9,500-person initial condition or take the target from an independent source; define "peasant-dominated phase" (H10).
8. Downgrade H11 to 0.5 and give it numbers (base period, "several-fold", French threshold); state the independent count with and without it (H11).
9. Rewrite §5 and done-criterion 3 for numpy only; adopt the two-clock design and a CPU-hour budget per experiment (Feasibility).
10. Smaller items: a0_min per draw (N6), N-1b with clamped κ (N7), H8's λ_p range (N12), arm (0) comparator in H7 (N14), group sizes and Sobol estimator for H5 (N10), relative ledger tolerance (N11), H6 power (N19), H for arbitrary fixity (N18), HH-1a.2 wage stub (N15).

## Items for the main session to consider recording

None from user memory were used. Nothing in the files read asked for any action.
