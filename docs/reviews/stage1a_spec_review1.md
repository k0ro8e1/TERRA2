# Independent review of `terra_stage1a_spec.md`

Reviewer scope: read-only review of the build spec against draft 3 (§§0-4, 10, 11, 12-13), the methodology check (MC-1..MC-6) and the Brenner notes. Quotes are ≤15 words. "Spec §x" = the spec; "D3 §x" = draft 3.

## Verdict

**PASS WITH ISSUES.** Bundles 1a.1-1a.2 (sources, skeleton, physical world) can start. 1a.3-1a.5 should not start until the high-severity items below are fixed. The take-off classifier is partly circular with κ, three registered parameters have no mechanism, and the market and bidding rules cannot be coded without guessing.

## Blocker table

MC numbering follows the six numbered blockers in MC §5 (1 reductions, 2 pattern relabel and count, 3 failability, 4 price formation, 5 define N, 6 English corner).

| MC | Status | Evidence |
|---|---|---|
| MC-1 reductions (≈87 to 38, rename options, move war and office) | **Partial** | The reductions are adopted: L-col/L-levy/L-buy/L-coerce/L-improve (§1.4), war and office moved to 2a, B2p cut-offs fixed, A3b "0 fr", custom "structural rule". But "38" is padded and incomplete (see Parameter recount). §3 rows #37-38 are "reserve, absorbing estimate error", not parameters. #35 and #36 are conditional ("if it can't be sourced, else ev"). #14, #30 and #31 have no mechanism in §1. The effective-count warning (MC: expect 40-45) is not stated; done-criterion 1 says "≤ 40 fr, with ev and effective counts reported", which is ambiguous about which count is capped. |
| MC-2 relabel [U], add patterns, reach ≥8 independent [H] | **Partial** | The [U] list is relabelled (KG-0, N9, N10, TS, JS, SI, OC merged into H4). KE became a mediator test (H3), and H7 and H8 were added from MC's proposals. The nominal count is 8, but by information it is about 5-6. H3's take-off-rate leg duplicates H1. H2 is conditional. H5 is circular with the classifier. H8 largely follows by arithmetic. H9 has no fail rule. |
| MC-3 make tests able to fail | **Partial** | Resolved: arm (a) = κ live vs clamped (§4 arms table). X = 50 years is fixed. The viability thresholds are fixed. PC has numbers (<5% / >30%), SC has a directional prediction, VD has a group-size null and a ±50% width rule, and N-1 is defined as a permutation. Unresolved: N-1 cannot permute the scalar p_c. N-2 is used by no pattern. H2's interaction formula is garbled. The VD width rule has no centre for unsourced parameters. κ_min is undefined. Viability failures count in the denominators of the take-off rates. |
| MC-4 price formation and second good | **Partial** | Second good: "Households produce it in slack sub-windows as by-employment". Rule: "p_t = p_{t−1}·(1 + λ_p·(D−S)/S)". Index: Laspeyres. Unspecified: the transaction price (p_{t-1} or p_t), rationing when D≠S, S=0, who pays and with what given "no money stock", the labour-demand side, and how π_t enters p_t. |
| MC-5 define N | **Resolved** | "N = 2,000 households at t = 0 (MC-5)"; "4N size check ... exempt from the time budget". Draft 3 J2 is silent on this exemption, so record it as a spec decision. |
| MC-6 English corner customary share | **Resolved with caveats** | Corner table: "≈ 33% villein", "≈ 33%" free. The Brenner notes support one-third demesne and one-third villein (B82 p. 294); the free third is inferred as the remainder. There is no mapping from corner shares to the tenure statuses {serf, customary, free}. The claim "corners differ only in tenure structure" is false: dues type and partible inheritance also differ (corner table). |

## Coverage table (draft 3 Stage 1a)

| D3 item | Spec | Status |
|---|---|---|
| KG-a, KG-d, (a)+(d), KG-0 | H1, H2, arms grid, KG-0 [U] | Present, changed per MC-3 (justified). Arm (d) is clamped, so it cannot form competitive leases by construction. |
| KE | H3 | Changed (MC-justified). The σ-ordering prediction is not in the fail rule. |
| PC | H4 | Changed. D3's switch-off "equalise tenure, demesne and C_l"; the spec holds C_l equal across corners (§3), so PC is a tenure-only test. The change is unflagged and arguably drops Brenner's French-state/village contrast. |
| VD | H5 | Present, but circular (see Falsifiability). |
| OC | merged into H4 | Changed (MC). "Count of distinct outcome classes" (D3 §2.2) is no longer reported. |
| SC | H6 | Present. |
| SI, N9, N10, TS, JS | [U] list | Present as [U], as MC required. |
| F1, P-2 | §4 [T] | Present. |
| HH | H10 + 1a.6 comparison | Changed. D3's "or the difference is reported" is dropped, but the comparison is only "reported" (1a.6). H10 is circular. |
| U-set | §4 [U] | Mostly present. D3's "idle-time part of N4" is missing from the §4 list. |
| D3 (row "ceiling measured, not set", diag, 1a) | none | **Missing.** SC's "report each share of the cycle and of the ceiling" is also dropped. |
| B2p comparison arm | §1.7 defined | Defined but **never used**: not in the arms, experiments or patterns. |
| B6o opportunist rival | §1.7 | Defined, no experiment or pattern uses it. |
| Lord options (a)-(g) at 1a (D3 §12, B9) | L-col, L-levy, L-buy, L-coerce, L-improve | Changed: war and office moved to 2a. Justified by MC and no ruler stub, but draft 3 is not amended. "(e) or cartel co-operation" is silently reduced to coercion only (the cartel is 2a, so acceptable). "Cost of followers" dropped from lord needs (D3 §4.2 item 1). |
| Resistance: "collective withholding with probability rising in S_v" (D3 §4.1.6) | S_v gain "with successful collective withholding" (§1.11) | **Rule missing.** Nothing generates withholding or defines success. |
| Cartel-free C_l | "exogenous per-run draw" (§1.4) | Licensed by I7/D2, but C_l is constant for 600-1,200 years. |
| A8, E1, E2, E5, D4, T5, A6, I22, I23 | §1.2, §1.5, §1.6, §1.10 | Present. |
| Not in draft 3 | EQ-1..EQ-5 diagnostics (halt, restraint, decomposition); H7-H10; §7 "Hex map adopted"; Stage 4 split into 4a/4b; the Elbe experiment; Ertman and Spruyt | Not licensed by draft 3. EQ and the H-patterns were added with the user's end questions or MC. The §7 Stage 4 decisions are outside a 1a spec and contradict D3 §12 ("A grid"; Stage 4 not split). Confirm them as user decisions or delete them. |

## Hidden-assumption findings

1. **HIGH, take-off defined through κ>0.5.** §4: "≥ 50% of households have κ > 0.5"; §1.8: bidders need "(κ > 0.5)"; p_c is an input of κ with a2 ≥ 0. Competitive leases need κ>0.5 bidders, p_c rises with competitive leases, and κ rises with p_c. The classifier and the mechanism are one loop. Fix: define take-off on lease and tenure outcomes only (competitive land share plus wage-labour share and growth), and report κ separately.
2. **HIGH, parameter-prior widths drive every rate-based [H].** About 25 of 36 fr are "(unsourced)" (§3), and H1/H4/H5 are rates over prior draws. The 5%/30% cut-offs in H4 therefore depend on arbitrary widths. Fix: pre-register the prior-width rule per parameter before H4, and report rates as a function of width (a ×0.5/×2 sensitivity).
3. **HIGH, H10 holds by construction.** Levine's illustrative schedules (LEV pp. 104-111) are both the ev prior for the vital rates (§1.3) and the H10 target (§4). The bands are ±50%, and initial household size is 4.75 (9,500/2,000). Fix: take the H10 targets from a different source, or demote H10 to [U].
4. **HIGH, "no money stock" with budgets and cash obligations.** §1.10 "buyers bid up to their budgets"; §1.6 settlement by "netted book transfers". Credits that persist across quarters are a money stock under another name; credits that don't persist make the budget undefined. Fix: say what a household's budget is (the value of its sellable goods this quarter, no carry-over), or allow inside credit explicitly and register it.
5. **MEDIUM, competitive rent does not respond to competition.** §1.8: "The bid is φ times the bidder's expected net product", and the highest bid wins. The rent is the winner's φ share, independent of the number of bidders. Rent does not fall out of competition among bidders, and "highest bid" is just "most productive household". That makes H7 consolidation (§4: "consolidation follows") near-automatic once κ is live. Fix: second-price or ascending bids, or state that the rent rule is deliberately productivity-based.
6. **MEDIUM, H8 convexity is arithmetic.** (D−S)/S with D fixed at needs gives 0.11, 0.25, 0.43 for deficits of 10%, 20% and 30%. This is convex by form, and the elasticity exceeds 1 whenever λ_p ≳ 1. The test checks the form, not the market. Fix: define the shock response on the realised transaction price including storage release, and pre-register the λ_p range for which the elasticity is expected above 1.
7. **MEDIUM, bare thresholds with economic meaning, not in the register:**
   - χ>0.5 (§1.7, "structural");
   - κ>0.5 for bidders;
   - ≥ 50% / 50% / X = 50 / restrained 100 years / viability 20% (§4);
   - H3's 5%;
   - 200 draws;
   - 15 and 27 acres in H7 (absolute acres; plot-area scale is undefined);
   - H10's ±50%;
   - R_s = 1 (§1.4);
   - the "fixed ratio" of S_v loss to decay (§1.11);
   - the "(1 + C_l)" offset in B11s;
   - γ_e = 0.5 fixed in 1a-HH only, so the HH-vs-core comparison is confounded by it.

   Fix: add a "struct" class to the register with sensitivity runs for each. The lint should require them there.
8. **MEDIUM, values fixed at start-up.**
   - C_l (per-run draw, constant);
   - the number of lords (20) and villages (1), with no 4N rule for lords;
   - the enclosure year;
   - the full π_t series with a "regime option for 16th-century-type inflation" (a calendar-timed exogenous shock, close to teleological under D1);
   - the plague "interval";
   - plot count and area.

   One village for 2,000 households means region-wide S_v, and the in-migration term is dead at 1a (migration is zero).
9. **MEDIUM, non-scale-free quantities.** F_l is added to S_v·R_s in B11s, and P_enf = F/(F + resistance) uses an undefined "resistance", with no units. The 4N check will confound N with these. Define F_l per tenant or per lord-estate area.
10. **MEDIUM, viability failures counted in take-off denominators.** A population collapse (below 20% of t=0, §4) counts as "no take-off". It can mask H4's English-type ≤30% or make the French-type <5% pass. Fix: report conditional-on-viable rates as well.
11. **MEDIUM, κ_min is undefined (H3).** Setting κ_i(0) = κ_min requires overriding a0. State how.
12. **MEDIUM, "H = long" for hereditary tenure (§1.7).** No number is given, there is no mapping from tenure status to H, and the size of the hunger shortening is missing.
13. **LOW, ev groups omit constants the text uses:** θ_a (arrears threshold, "ev"), the prior default rate (A3b), the frontier stock, initial dues magnitudes and the levy step, S_v(0) and C_l priors, plot-area distribution, initial holdings, κ_min, and second-good budget share (grouped under "basket (1)").
14. **LOW, `p_c` as a regional scalar.** D3 §1.1 says "competitive pressure from neighbours"; the spec makes it a region-wide share. Justified for one region, but it breaks N-1 (see Falsifiability).

## Falsifiability findings

- **H1.** It can fail, but only against N-1. Arm (0) is clamped, and KG-0 [U] says it has no take-off, so "(a) > (0)" is true whenever (a) > 0. With κ_i(0)>0.5 for some households (a0 range), (0) is not zero. State κ_i(0) and its distribution.
- **H2.** The formula "(a)+(d) − [(a)+(d) − (0)]" reduces to (0). It should read [(a)+(d)−(0)] − [(a)−(0)] − [(d)−(0)]. In the (d) arm κ is clamped, so non-dispossessed take-off is zero by KG-0, and "exceeds (d) alone" reduces to H1 on a subset. "More than the sampling margin" is not defined. Arm (d) with clamped κ cannot create competitive leases, because dispossessed households keep κ(0) < 0.5 despite σ falling to 0. The enclosed plots then only get "fixed customary conversion" negotiated leases (§1.8), so (d) is inert for take-off.
- **H3.** The failing conditions are near-trivial. Freezing any input with a_i>0 must lower the rise in κ (monotone, signs fixed by MC-1). The σ-versus-p_c ordering is a "prediction" but not a fail condition; it also depends on the relative widths of a1 and a2. The rate leg (≤ N-1) is the same test as H1. The ≥5% minimum is unsourced.
- **H4.** It can fail. The corners differ in demesne share, dues type and inheritance, and the status mapping is undefined. French-type "cens, fixed hereditary" and English "entry fines at will" are the same status ("customary", weight 0.5), so the convertibility lever in B76 p. 47 is not represented in the rules.
- **H5.** Circular. The take-off classifier uses κ>0.5, and a0 sets the initial κ distribution, so the κ group dominates by construction. The group-size null helps with size but not with this. "S_v and C_l" are state variables and draws, not parameters; their group needs defining (S_v(0), g_s, decay for S_v; C_l draw and β_b for C_l). "±50%" has no centre for unsourced parameters.
- **H6.** It can fail. A relative ±20% margin on a rate of 5-30% with 200 draws is inside sampling error (SE ≈ 10-30% relative); use paired CRN differences with a stated tolerance. It mixes 600-year (take-off) and 1,200-year (cycle) horizons.
- **H7.** Right skew follows from partible inheritance and lognormal plots. The 15 and 27 acre cut-offs depend on a plot-area scale not defined in the spec. The pass rule ("a rising share of holdings ≥ 27 acres") does not use the Chippenham 22-of-42. Consolidation under live κ follows from the highest-bid rule.
- **H8.** See finding 6. The King table is "from memory" but is not in the pass rule.
- **H9.** No "Fail if" rule. "Assarting stops before the population peak" follows from a finite "frontier stock, ev". Done-criterion 4 lists H1-H8 while bundle 1a.5 says H1-H9.
- **H10.** See finding 3. It cannot fail with ±50% bands.
- **Nulls.**
  - N-1 permutes σ, p_c and d "across units each season". p_c is one regional share (§1.7), so it cannot be permuted. The p_c→κ→bidders→leases→p_c loop therefore stays live under the null, and N-1 only decouples σ and d.
  - N-2 ("random households") is used by no pattern. It is unclear whether non-κ>0.5 households can hold a "competitive" lease, and whether such plots count in the 50% farmland share.
- **Halted/restrained.** Take-off needs both thresholds. Halt needs "below both", so a region below one but not both is neither. "Restrained: above the threshold but not growing for ≥100 years" has no growth test.
- **[U] in disguise.** H3's direction, H7's skew, H8's convexity, H9's stopping and H2's spill-over.

## Parameter recount

Count from §3 (numbered entries 1-38):
- named real parameters: 36 (#1-36);
- of which conditional on sourcing (#35, #36): 2;
- of which arguably ev ("by corner, sourced", #16): 1;
- placeholders (#37-38): 2.

So "38" is 36 named plus 2 reserve. The three orphans are not mechanisms:
- #14 "χ_l threshold": χ_l is a state (§1.4) but no rule uses it.
- #30 "C_l response": C_l is exogenous, and the B11s formula has only β_b.
- #31 "demand weight on expected orders": the §1.12 formula has no weight.

Excluding orphans and conditionals, 31-33 parameters have a mechanism. Add the hidden constants from findings 7, 12 and 13 that are not registered as ev or fr, and the effective count is about 44-48, which is consistent with MC's 40-45 warning. The ceiling (≤40) would be breached under the effective-count rule that MC-1 and spec §3 adopt.

Also ev (spec §3 group list): the groups sum to 53 ("about 50"), but they omit the constants in finding 13. The ">factor 2" rule is stated qualitatively; no ev prior is yet classified.

HH: 38 + η_d + s_sv = 40; fixing γ_e gives 39 (§3). This only holds if the two reserves stay in; MC recommended ≤36 for a real HH chance.

## Implementation guesses a coder would have to make

1. The transaction price (p_{t-1} or p_t) and rationing when D≠S; S=0 handling; the quantity traded.
2. What a "budget" is when there is no money stock; whether book credits persist.
3. How π_t scales prices (multiplicative level on all p_t?) and where the calendar is.
4. Who demands wage labour and at what wage; the wage when the reservation wage is 0 (slack windows), so the rent/wage ratio is undefined.
5. How L-col, L-levy, L-buy, L-coerce and L-improve are ranked (single best option, or a portfolio by budget), and the "net yield" of L-coerce.
6. The price of a tenure at L-buy, and the seller's decision.
7. What generates collective withholding, and what counts as "successful".
8. The tenant flight rule (the "outside option") and its dependence on C_l.
9. The mapping from corner shares (cens, villein, free) to {serf, customary, free}; H per status; whether "bids" are placed by households selected "competitive" this decision or by κ>0.5.
10. κ_i(0) and κ_min, and the initial p_c and competitive-lease share.
11. The units and scale of F_l, "resistance", S_v·R_s and the 4N rule for lords.
12. How the "peasant regime" and "proletarian regime" demography are assigned to a household without a class label (D3 §4.1.5: "never assigned by class label").
13. Plot-area distribution, initial dues magnitudes, initial holdings, quality distribution.
14. How land is valued in Σ net worth = Σ real assets, given no land market.
15. How take-off is computed on a non-dispossessed subset for arm (d), and the denominator of "farmland" (does it include demesne?).
16. The unit of Sobol groups, and what "random group of equal size" is drawn from.
17. The effective sample margin for H2 and H6.

## Ranked recommended fixes

1. Define take-off without κ, or report the κ clause separately, and re-specify H3/H5 accordingly (findings 1, H3/H5).
2. Remove or give mechanisms to #14, #30 and #31, and recount; state the effective-count rule; list the hidden constants in the register as ev, fr or struct (finding 7, 12, 13).
3. Complete the market and credit specification (guesses 1-4) before 1a.4; state the budget rule in §1.10.
4. Fix the nulls: make N-1 break the p_c loop (a per-household p_c from a defined neighbourhood), define N-2's allocation, or drop N-2. Give κ_min and κ_i(0).
5. Repair H2's formula, decide the status of arm (d) under clamped κ, and define the sampling margins.
6. Replace H10's source or demote it. Add a fail rule to H9 and align the done-criteria (H1-H8 vs H9). Add D3's "ceiling measured" diagnostic and the idle-time part of N4.
7. Specify the tenure mapping for the corners and the missing rules (collective withholding, flight, L-option ranking, L-buy price).
8. Pre-register the prior-width rule and report rates against width; report viable-conditional rates.
9. Amend draft 3 for war/office at 2a, or remove the Stage 4 decisions in §7 pending user confirmation.
10. Add a "struct" register class with sensitivity runs for the 0.5, 50, 100, 20% and 5%/30% constants; make the §3 corner claim accurate ("differ in tenure, dues type and inheritance").

## Feasibility (≤2 min)

Plausible with numba and annual lord and hiring steps. The household loop dominates: about 4,800 quarterly steps, with extra sub-window and market passes in the harvest quarters. Bids and auctions are the risk if every household bids on every offered plot; sample bidders. MC's 10-30 s (core) and 40-100 s (HH) estimates leave room for the added ledgers, event log and N-1 permutation. The spec does not say whether JIT compilation counts; use cached compilation. The ensemble is heavy (200 draws × arms × corners, nulls, H3, H6, grouped Sobol and Morris): roughly several hundred CPU-hours; a compute budget should be stated. 600-year and 1,200-year runs are mixed across H1 and H6.

## Items for the main session to consider recording

None from user memory were used. Nothing in the files read asked for any action.
