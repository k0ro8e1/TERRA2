# TERRA v2 Stage 1a: build specification, v1.2

*28 Nov 2026. v1.2 replaces v1.1 after the second independent review (`critiques_r2/stage1a_spec_review2.md`, cited as R2-Nn for its new problems and R2-g for its implementation guesses) and the Bundle 1a.1 sourcing reports (`sources/priors_agronomy.md` = SRC-A, `sources/priors_demography_tenure.md` = SRC-D). v1.1 is archived as `terra_stage1a_spec_v1.1.md`.*

**What changed from v1.1 (v1.2):**
- **User decisions (28 Nov).** Arm (0) is replaced as the baseline by **arm (L)**, in which competitive leasing is allowed but lords do not convert tenure (§1.8); arm (0) survives only as a [U] check (R2-N1). **The ceiling of 40 applies to fr only**; the effective count is a reported diagnostic computed in the pre-freeze screen (R2-N9).
- **Reachability.** The land clause now counts *market-allocated* land; demesne can be leased out, free holdings can be sold, and the labour-day denominator is defined. A constructed-world [U] check proves the classifier can fire (R2-N2).
- **Market.** Trade at the posted price, then update, which removes the budget circularity; wages, rents and UA dues have a settlement rule (R2-N3).
- **Leases.** Bidder pool, fallback, expiry, multi-plot holdings and a rent-based conversion test are specified (R2-N4). Households have home cells and lords have estate blocks (R2-N5).
- **Calendar.** Winter corn is sown in Q4 and spring corn in Q2 (SRC-A flag 1). Slow processes run on an annual clock (R2 feasibility).
- **Patterns.** H10 and H11 are repaired and counted 0.5; H11's target uses Clark's rents (×8-9), not Levine's ×20 (SRC-D). Counts are restated (§4).
- **Register.** Orphans #4 and #6 removed; partible share moved to ev; struct values filled; new struct constants registered; r_p renamed (R2 recount). fr = 30 core, 32 HH.
- **Numba** is installed and used for hot loops, with a pure-numpy fallback (§5).

**What changed from v1.0 (v1.1):**
- **Take-off and routes.** Take-off is now defined on outcomes only (RV-1). Routes are defined as channels that convert tenure, and κ is always live. This removes the circularity and makes the enclosure arm work (RV-5).
- **Parameters.** The three orphan parameters are fixed or removed, a "struct" register class is added, and the parameters are recounted (RV-2, RV-10).
- **Market and nulls.** The market and budget rules are complete (RV-3). The nulls are fixed (RV-4).
- **Patterns.** H2 is repaired (RV-5). H8 and H10 are repaired (RV-6). A rent/wage pattern is added (H11). The missing rules are specified (RV-7).
- **Reporting.** Prior widths, and rates conditional on a viable run, are pre-registered (RV-8).
- **Scope.** The §7 Stage 4 items are separated into the user's decision and my proposals (RV-9).

---

## 0. Goal and limits

**Goal.** Test **H-1a**: inside one agrarian region, can market compulsion emerge from non-market rules when tenure-conversion channels are open? And can that be told apart from exogenous enclosure, from soil dynamics, and from the hand-set strength of villages and lords?

- **What it can show:**
  - whether the hinge is sufficient in a stylised one-region setting;
  - the decomposition of how the landless class grows (EQ-3);
  - reversals of take-off caused by lords re-binding tenants (part of EQ-4).
- **What it cannot show:** H-1b, geography, state formation, or capitalist dynamics.
- **Passing does not mean these rules explain English history.**

**Out of scope at 1a:**
- money stock, merchants;
- contract-form choice, Smithian and Chayanov rivals;
- technology change, Cohen arms;
- the Tilly-Levine switch, endogenous expropriation;
- ties, contention, rulers;
- war and office (moved to 2a; draft 3 is amended to match);
- wood, waste, deposits.

---

## 1. World and agents

### 1.1 Scale and time
- **Population.** N = 2,000 households at t = 0. In 1a-HH, household sizes are drawn from the Levine-schedule stable age structure run forward 50 years before t = 0 (burn-in), **not** set to a target mean, so H10 is not built in (R2-H10). The population then moves.
- **Lords.** 20, scaled by N: there is one lord per 100 households at t = 0, and the 4N check uses 80 lords (struct).
- **Land.** 3 plots per household at t = 0 (struct; 6,000 plots at N, 24,000 at 4N; R2-N20), laid out on a **2-D lattice** inside the region so that "neighbours" are defined (RV-4). A plot is a bundle of strips (SRC-D).
- **Estates and homes (R2-N5).** Each lord holds a contiguous block of the lattice (a Voronoi cell around a random seed point). Every household has a **home cell**; a new household inherits its parent's home cell, and a landless household keeps it. Local quantities (p_c) are measured around the home cell.
- **Village.** One community with scalar S_v.
- **Two clocks (R2 feasibility).** **Quarterly:** markets, labour sessions, dues and rent settlement, consumption, plague and famine mortality. **Annual (at Michaelmas, end of Q3):** soil N, herd, household formation and inheritance, κ and σ updates, p_c, lord options, conversions, lease expiry and auctions, enclosure. Quarters: Q1 Jan-Mar, Q2 Apr-Jun, Q3 Jul-Sep, Q4 Oct-Dec.
- **Peak sub-windows (SRC-A).** Q4: winter-corn sowing (2 sub-windows). Q2: spring-corn sowing and fallow ploughing (2). Q3: harvest (2). Q1 is slack (threshing, by-employment). The winter/spring crop split is ev.
- **Run lengths.**

  | Run length | Patterns |
  |---|---|
  | 600 years | H1-H5, H7, H11 |
  | 1,200 years | H6, F1, P-2, and H6's cycle leg |

  H6's take-off leg is measured over the first 600 years of the 1,200-year runs, so it uses the same horizon as H1 (RV-f, H6).
- **Random streams.** Independent streams, with common random numbers (CRN) across arms and nulls.
- **Compute budget.** About 300 CPU-hours for the confirmatory ensemble (§4), plus about 150 for screening (RV feasibility).

### 1.2 Land and soil
- **Plot attributes:**
  - lattice position, area (ev distribution), quality q;
  - nutrient state N, use {arable, pasture, fallow};
  - holder, tenure (§1.5), lease remaining.
- **Soil balance:**

  N' = N + a_f·fallow + a_m·manure + a_l·legume − h·yield − ℓ·N − e·N

  The fallow, manure, legume, harvest-uptake, leaching and erosion coefficients (a_f, a_m, a_l, h, ℓ, e) are all ev; a constant base supply b_N (deposition plus background fixation, ev, 15-30 kg N/ha/yr) is added (SRC-A §3). Units are kg N/ha. Several of these are C-tagged and span more than ×2 (SRC-A flags); they are swept in the pre-freeze screen.
- **Yield.** Y = Y_max(q)·N/(N+K_N)·W_t·(1 − π_w·missed share).
  - K_N (nutrient half-saturation) and π_w (missed-window penalty) are fr.
  - W_t is weather: AR(1) plus multi-year runs (ev).
- **Land-use lags** are ev.
- **Herd and feed.**
  - Oxen depend on pasture plus a fodder share of grain (ev, sourced).
  - Plough-days scale with oxen. Manure scales with the herd.
  - The herd is culled when hunger crosses θ_h.

### 1.3 Households
- **State:**
  - plots by tenure;
  - grain, second-good stock and herd;
  - labour-days per sub-window;
  - dues owed and arrears;
  - κ.
  - In 1a-HH only: individual members.
- **Basket.** A grain requirement per adult-equivalent, plus a budget share for the second good (both ev). Second-good demand is a fixed budget share (no elasticity parameter; R2 orphan #6 removed).
- **Demographic regime is set by situation, not by label** (RV guess 12).
  - A household **holding a niche** (any plot) follows niche-limited formation with elasticity η_n (fr).
  - A **landless** household follows formation driven by wage opportunity with elasticity η_w (fr).
  - Fertility and mortality schedules are ev, taken from Levine's illustrative schedules (LEV pp. 104-111), tier D. **Correction (SRC-D):** Levine's peasant replacement uses 3.75 where 4.75 × 5/6 = 3.96; the register uses the corrected schedule (replacement ≈ 1.2).
  - **Niche-limited formation:** a holder household's children form new households at rate proportional to (vacant niches / candidates)^η_n, where a niche is a plot holding ≥ h*_min (struct). In 1a.2, before tenure exists, every plot is a niche (R2-g12).
  - Partible or impartible inheritance by corner (ev; England 0.1-0.6 by region, France C-tagged 0.2-0.7).
  - Surplus children with no niche join the landless pool.
- **1a-HH additions.** Persons age.
  - Youth enter service at about 14 (ev) and move between households.
  - Dismissals respond to the grain price with elasticity η_d (fr). Dismissed servants become day labourers and marry younger.
  - s_sv, the service share, is fr.
  - Marriage matching and hiring are annual.
- **Shocks.** Plague is stochastic, with a hazard that depends on time since the last pandemic (SRC-D): a pandemic shock (rare; mortality 0.35-0.55), a recurrence regime (hazard ≈ 0.15-0.22/yr decaying with time; median mortality 0.08) and a quiet regime. No calendar timing. Famine mortality follows the harvest shortfall against the basket.
- **1a.2 stub (R2-N15).** Before the market exists (1a.4), wages and prices come from an exogenous stub series; 1a.4 adds a swap test (stub off, market on) to the [U] list.

### 1.4 Lords
- **State:**
  - demesne and tenants by tenure;
  - coercive stock F_l, measured **per tenant** so it is scale-free (RV-f9);
  - income and political-accumulation spending;
  - **χ_l**, the share of income from extra-economic claims.
- **Needs.** Maintenance plus political accumulation P_l = p0·(mean rival F_l / own F_l)^p1 (fr p0, p1). The cost of followers is folded into p0 at 1a.
- **Options.** One option per year: the best by net yield that the lord's budget can afford (RV guess 5).

  | Option | What it does | Net yield |
  |---|---|---|
  | L-col | Colonise one block of frontier land (frontier stock ev; cost scale fr) and settle it on customary tenure | Capitalised dues on the new plots at ρ_l, minus clearing cost |
  | L-levy | Raise fines or services by one step, set by dues-step size (struct) | Expected extra dues × (1 − P(resistance success)) |
  | L-buy | Buy a tenure offered by an exiting or arrears household | Capitalised **expected competitive rent** (if any competitive lease exists within r_pc; otherwise capitalised dues) minus the price, which is capitalised current dues at ρ_l (fr). Non-zero only when market rent exceeds dues (R2-g7) |
  | L-coerce | Raise F_l | Expected extra levy plus binding success, over the cost |
  | L-improve | Demesne investment | Return on demesne worked with hired labour at the expected wage, over cost at ρ_l |
  | **L-lease (new, R2-N2)** | Put demesne plots out to competitive lease, or take expired leases back in hand | Expected second-price rent minus the in-hand net yield (output minus hired-labour cost at the expected wage) |

  **Levy and coercion efficiency** is one fr. **Budget:** the lord's grain stock plus this year's dues and rent receipts, minus maintenance (ev, a multiple of the basket) and P_l; an option is affordable if its cost ≤ budget (R2-g7). F_l(0) is drawn from the C_l-linked prior (ev).
- **Tenant selection by bid (χ_l mechanism, RV-2).** When χ_l < θ_χ (fr), the lord offers vacant and newly converted plots as **competitive leases**. When χ_l is higher, he reimposes customary or servile tenure on them. This is the Brenner-Wood point that a landlord's income strategy follows his own dependence on the market.
- **Binding (B11s; the Stage 1 default; tier E).** After losing tenants (flight or an arrears exit), the lord tries, once per year per lost tenant, to re-bind the household to a vacant plot on serf status for one generation, with probability

  P_bind = logistic(β_b·(F_l − r0·S_v) + c_C·C_l)

  - β_b and c_C (the C_l response, RV-2) are fr. The offset r0 is struct.
  - C_l is drawn from a prior and held constant within a run (stated as a 1a limitation; it becomes endogenous at 2a).

### 1.5 Tenure: two dimensions (RV-7; corners)
Each lord-tenant tie has a **status** and a **dues fixity**.

| Status | Lord's weight on a contract change |
|---|---|
| serf | 1.0 |
| customary | 0.5, plus court review with probability S_v·c_court |
| free | bilateral |

| Dues fixity | What it means |
|---|---|
| fixed | dues are frozen by custom, as with the French cens |
| arbitrary | entry fines are "at will" when the holding changes hands. This is **convertible**: at succession the lord can raise the fine to the competitive rent, or convert the plot to a lease if his weight ≥ θ_rev (B76 p. 47) |

- The status weights and c_court are ev (c_court C-tagged, 0.05-0.6; SRC-D). θ_rev is fr.
- **Initial mapping (R2-g5).** English villein land is split into serf status (the share owing week-work, ev ≈ labour services' 25-33% of villein rents) and customary status; a share of English customary land carries arbitrary fines (ev, C-tagged 0.5-0.8: "a plurality", SRC-D). French cens land is customary and fixed. Free land is free and fixed.
- **Conversion test (R2-N4).** At succession on an arbitrary plot, the lord converts only if his weight ≥ θ_rev **and** the expected competitive rent exceeds current dues plus the expected entry fine. So conversion responds to the market, not to status alone.
- **Horizon for arbitrary fixity (R2-N18).** A holder on arbitrary fixity uses H_arb = H_her × h_arb (struct, 0.5), because the next fine is "at will".
- **Custom.** The customary level of each due is its level at t = 0, updated only when a levy step survives 20 years without successful withholding (struct `custom_lag`).
- Every change to status or fixity is a rule-record change and an event-log entry.

### 1.6 Dues, custom and the unit of account (UA)
- **Dues** are paid as labour-days, grain or nominal UA, by plot type (ev share per corner).
- **Custom** is the historic dues level. The rule is structural.
- **The UA and π_t.** There is no money stock.
  - **Budget rule (RV-3, R2-N3):** a household's budget in a session is the UA value, at the **posted** price, of what it sells in that session, plus wage and rent receipts from earlier sessions this quarter. There is no carry-over credit.
  - **Settlement (R2-N3).** Wages are paid by employers at the end of each labour session, in grain valued at the posted grain price (an employer without enough grain cannot hire beyond its stock). Rents and UA dues are settled at the harvest-quarter session in grain at the posted price; a shortfall becomes arrears in L3.
  - The only claims carried between periods are dues and rent arrears, which are registered claims in L3.
  - The UA price level P_t follows an exogenous inflation process π_t: a stochastic drift drawn from an ev prior (documented medieval price trends). **It is not calendar-timed** (RV-f8, which removes the 16th-century regime option). All nominal prices are p_t^real × P_t. Fixed nominal dues lose value as P_t rises, and this is booked as a revaluation.

### 1.7 κ and the reproduction rules
- **κ:**

  κ_i = logistic(a0 + a1(1 − σ_i) + a2·p_c,i + a3·d_i), with a1, a2, a3 ≥ 0 (4 fr).

  - σ_i is the share of the basket from non-market access (defined below).
  - **p_c,i is local:** the share of market-allocated farmland within lattice radius r_pc of household i's **home cell** (r_pc struct; RV-4, R2-N5, R2-N16). Computed annually by a summed-area table.
  - d_i is the household's cash share of obligations.
- **κ at t = 0** comes from the initial state. With no competitive leases at t = 0, p_c = 0 and d_i comes from the corner's dues mix. **κ_min** (for H3) is set per draw by a0_min = logit(κ_min*) − max_i[a1(1−σ_i) + a2·p_c,i + a3·d_i] at t = 0, with κ_min* = 0.05 (struct), so every κ_i(0) < 0.05 (R2-N6).
- **σ_i** is the share of last year's basket covered by own production plus dues-free access, computed once a year from last year's flows (no iteration; R2-g13). For a landless household σ_i = 0 and d_i = 1.
- **χ_i**, the coerced share, comes from the tenure arena and binding.
- **Selection.** Once a year, at Michaelmas, each household draws its active constraint set for the coming year: competitive with probability κ_i; otherwise coerced if χ_i > χ* (struct, 0.5); otherwise subsistence-first. The draw holds for every decision in that year, so a household cannot bid as competitive and pay dues as coerced in the same year (R2-g4). The rules are lexical.
- **Subsistence-first:**
  - plan to cover basket, seed and dues, with dues paid first;
  - sell surplus only;
  - keep the land unless arrears exceed θ_a (ev, sourced from manorial arrears practice or else struct).
- **Coerced:** labour services in the windows set by the lord, then subsistence-first.
- **Competitive:**
  - cover rent plus basket through the market;
  - bid for competitive leases;
  - exit if arrears exceed θ_a.
- **Fertility horizon (B6h).** Choose fallow share, manure effort and a soil-mining flag by comparing the discounted future yield over horizon H with this season's shortfall.

  | Tenure | Horizon H |
  |---|---|
  | hereditary, fixed (customary or free) | H_her (struct, 30 years ≈ one generation) |
  | hereditary, arbitrary | H_her × h_arb (struct, 0.5) |
  | lease | remaining term |
  | serf | H_her × (1 − exaction share) |

  Under hunger (basket cover < θ_h), H × h_s (struct). The discount rate δ_h, θ_h and the manure effort cost c_m are 3 fr.
- **Pure-Brenner arm (B2p).** A three-way rule with σ/χ cut-offs fixed structurally. Used in experiment **E-BP** (§4), reported but not counted.
- **Opportunist rival (B6o).** Switches to competitive behaviour if the expected market gain exceeds basket risk by θ_o (fr). Used in experiment **E-OP**, reported but not counted.
- **Reservation wage.** Zero in slack sub-windows; at peaks, the own-plot return plus a risk premium r_risk (fr; renamed from r_p, R2-N16).

### 1.8 Routes as tenure-conversion channels (RV-1, RV-5, R2-N1; user decision 28 Nov)
**κ is always live in every arm.** Market dependence is by definition the response to losing non-market access, so it is never frozen. **Routes are the channels by which tenure changes.** The arms are **additive**: each route is switched on over the baseline arm (L), and nothing is rewritten (user J4).

| Arm | What it does |
|---|---|
| **Arm (L) competitive-leasing baseline** | Competitive leasing exists: lords may put **demesne** out to lease (L-lease), **vacant** plots (no heir, plague deaths, flight, arrears exits) are offered at auction, and **free** holdings that change hands are sold to the highest competitive bidder. Lords may **not** convert customary or serf plots at succession, and the χ_l tenant-selection rule is off: an occupied customary plot stays customary when it is inherited. No enclosure |
| **Route (a) Brenner** | Arm (L) plus: lords use convertible (arbitrary) fixity at succession, under the conversion test (§1.5), and the χ_l tenant-selection rule (§1.4), to place customary plots on competitive leases |
| **Route (d) enclosure add-on** | Arm (L) plus one event at a year drawn from a prior (ev, not calendar-timed). It converts a documented share s_enc (ev) of customary plots, chosen as contiguous blocks within estates, to demesne, offered on competitive leases. Dispossessed holders keep their herd and grain, lose the plot, and so lose σ |
| **Arm (0) (unit check only)** | No competitive allocation of any kind: vacant plots return to customary tenure, demesne stays in hand, no conversion, no enclosure. It must give zero take-off (KG-0 [U]). It is **not** a comparator for any [H] pattern |

### 1.9 Leases and the landless pool
- **Competitive lease (R2-N4):**
  - **Bidder pool.** Households drawn competitive this year (κ draw), with grain at least one year's seed for the plot, anywhere in the region (one village region at 1a). Up to K_bid (struct, 10) bidders are sampled per plot.
  - **Bid** = φ × the bidder's expected net product: expected yield at the plot's quality and current N, minus seed, minus hired labour beyond the household's own days at the expected wage (φ fr). So capacity limits bids, and households with labour and grain bid more.
  - **Second-price rule:** the winner pays the *second-highest* bid, so rent responds to how many bidders there are (RV-f5). The rent elasticity to bidder count is reported (R2-N8).
  - **Multi-plot holdings.** Plots are auctioned once a year in random order; a household may win at most w_max (struct, 1) plot per year. Consolidation therefore happens over years.
  - **Fewer than 2 bidders:** the plot is let on a **negotiated lease** at historic dues for one term and re-offered at expiry.
  - **Expiry.** Lease terms are drawn from the ev prior (England 15th-16th c. mean 21-30 years; France 6-9 years; SRC-D). At expiry the plot is re-auctioned; the incumbent may bid with no preference.
- **Sale of free holdings (arm L).** A free holding that changes hands outside inheritance is sold to the highest competitive bidder at the capitalised second-price bid (at ρ_sale = the median household discount rate, struct); it stays free and counts as market-allocated.
- **Negotiated lease (1a):** customary conversion at historic dues. The full contract choice comes at 1b.
- **The landless pool is endogenous:** surplus children, arrears exits, flight and enclosure.

### 1.10 Markets (RV-3)
- **Two goods.** Grain, and a cloth-and-tools composite, made by households in slack sub-windows. The composite is labour-days plus a wool input from pasture (ev).
- **Quarterly posted-price market** (twice in harvest quarters). Each session runs in this order (R2-N3):
  1. **Labour session first** (peak quarters): vacancies and supply at the posted wage w_{t−1}; trade at w_{t−1} with pro-rata rationing; wages paid in grain at the posted grain price.
  2. **Goods session:** sellers offer their surplus, plus whatever they must sell to meet obligations. Buyers state demand at the **posted** price p_{t−1}, within budget (§1.6) and with needs given priority.
  3. **Trade at p_{t−1}.** Rationing is pro-rata on the short side.
  4. **Price update for the next session:** p_t = p_{t−1}·(1 + λ_p·(D − S)/max(S, s_min·S̄)), clipped to ±c_max per session (s_min and c_max struct). λ_p is fr. The wage updates by the same rule and the **same λ_p** (no new parameter), floored at the mean reservation wage.
  5. Unsold grain is stored with spoilage (ev). Released stocks enter S in the next session.
- **Labour market.**
  - **Demand:** households and lords whose planned sub-window labour exceeds their own labour-days post vacancies, up to the point where the expected marginal yield equals the wage.
  - **Supply:** households whose reservation wage is below the posted wage.
  - **In slack windows** the wage is set by the second-good labour product, so it is not zero. That keeps the rent/wage ratio defined.
- **Price index:** Laspeyres over the two goods (t = 0 weights) × P_t.

### 1.11 Enforcement, compliance, S_v, resistance and flight (RV-7)
- **Enforcement.** A lord-paid flow at unit cost c_e (fr) per tenant. It decays when unpaid, at rate δ_s, which is shared with S_v's decay (1 fr).
- **Compliance.** Monitored compliance = 1; unmonitored compliance = p_u (fr).
- **Collective withholding.** When a lord's demanded exaction exceeds custom × (1 + w*) (w* struct), that lord's tenants withhold together, as one decision **per estate per year**, with probability S_v (R2-g6).
  - Withholding **succeeds** if the lord's levy fails, which happens with probability 1 − P_enf.
  - P_enf = F_l / (F_l + r0·S_v), per tenant, so it is scale-free.
  - A success raises S_v by g_s (fr). S_v decays at δ_s.
  - The in-migration term is dormant at 1a, since there is no migration (stated).
- **Flight.** A tenant facing binding or excess exaction flees, joining the landless pool or the frontier, with probability f0·(1 − C_l)·hardship. f0 is fr. Hardship = the basket shortfall share.

### 1.12 Output and expectations
- **Demand:** D_i = σ_i·N_i + C_i·P_enf + M_iᵉ, with no extra weight (the orphan #31 is removed, RV-2).
- **Output:** Q = min(D, fund capacity, land cap).
- **Expectations:** adaptive, with gain γ_e fixed as struct (0.5) **in both 1a-core and 1a-HH**, so the comparison between them is not confounded (RV-f7).

---

## 2. Ledgers ([U] identities, checked every step; tolerance 1e-9)

| Ledger | What it covers |
|---|---|
| **L1 physical** | Grain, second good, nutrients, herd, wool and labour-days |
| **L2 fund time** | Engaged, structural idle (including fallow) and slack, per plot, ox and household and per sub-window. Maintenance m0 + m1·hours. **Idle-time part of N4 [U]** (RV-6) |
| **L3 claims** | Dues, rents and arrears, both sides at face value. Provision = arrears × the ev prior default rate (struct-sourced). Net-worth check: **land is valued at capitalised competitive rent where any competitive lease exists in the lattice radius; elsewhere it is carried in physical units and excluded from the UA total, with the exclusion reported** (RV guess 14). When a plot enters the valued set, the jump is booked as a **revaluation** line so the identity holds (R2-N11) |
| **L4 population** | Tilly identity per category (serf, customary, free, leaseholder, landless, servant (HH), lord). ε and ψ recorded |
| **L5 coupling** | Physical × UA prices = book settlements per session |
| **L6 net energy** | Soft limit on extraction. Overdraw comes out of seed, then herd, then basket, in that order |

Tolerance is **relative** to the gross flows of the step (R2-N11).

---

## 3. Register for Stage 1a

**Four value classes (RV-10):**

| Class | Meaning |
|---|---|
| **fr** | free; screened and calibrated |
| **ev** | sourced prior; screened, not calibrated |
| **struct** | modelling convention or threshold; given a ±50% robustness sweep, never calibrated |
| **diag** | no value |

- **The ceiling of 40 applies to fr** (user decision 28 Nov; matches draft 3 §12).
- **Effective count** = fr + every ev whose prior spans more than ×2 + every struct that the pre-freeze robustness screen shows to move any [H] verdict. It is a **reported diagnostic**, computed in the pre-freeze screen (1a.5) so it is known before the freeze, not after (R2-N9). Struct constants that *define* a pattern (take-off thresholds, H4 cut-offs, viability floor) are swept and reported but excluded from the effective count.
- **Wide ev** are sampled over their prior ranges in the pre-freeze screen and in the confirmatory ensemble, so the [H] verdicts integrate over them rather than resting on a centre.

### 3.1 Free parameters (1a-core): 30

| # | Parameter | Row |
|---|---|---|
| 1 | K_N (nutrient half-saturation) | E1b |
| 2 | π_w (missed-window penalty) | T1 |
| 3 | second-good labour coefficient | T1 |
| — | ~~strength of E2 draw-down feedback~~ removed (orphan; overdraw comes out of seed, herd, then basket, in that order, with no coefficient) | E2 |
| 5 | λ_p (price and wage adjustment speed) | A6/market |
| — | ~~ε_2~~ removed (orphan; fixed budget share) | B3 |
| 7 | c_e (enforcement unit cost) | I4 |
| 8 | δ_s (enforcement and S_v decay) | I4/I6 |
| 9 | g_s (S_v gain from success) | I6 |
| 10-13 | a0-a3 (κ) | I8/B2 |
| 14 | θ_χ (lord tenant-selection threshold) | I8/§1.4 |
| 15 | φ (bid share) | I9 |
| 16 | θ_rev (reversal threshold) | I22 |
| 17 | p_u (unmonitored compliance) | B5 |
| 18 | r_risk (risk premium; renamed) | B6/B7 |
| 19-21 | δ_h, θ_h, c_m (fertility horizon) | B6h |
| 22 | θ_o (opportunist threshold) | B6o |
| 23-24 | p0, p1 (political accumulation) | B9 |
| 25 | colonisation cost scale | B9 |
| 26 | levy/coercion efficiency | B9 |
| 27 | ρ_l (lord discount rate) | B9/B10 |
| 28 | β_b (binding) | B11s |
| 29 | c_C (C_l response in binding) | B11s |
| 30 | f0 (flight) | §1.11 |
| 31 | η_n (niche-formation elasticity) | D1 |
| 32 | η_w (wage-opportunity elasticity) | D2 |
| — | ~~partible-inheritance share~~ moved to ev by corner (SRC-D) | I9 |

- **1a-HH adds** η_d and s_sv, giving **32**. (s_sv has a usable ev centre of 0.6 from Kussmaul via SRC-D; it stays fr because the service share is an output the HH model should partly produce.)
- Removed in v1.2: #4, #6 (orphans), #33 (to ev).
- Removed since v1.0:
  - #31 orphan (expected-orders weight) and the two reserve placeholders;
  - herd fodder share and spoilage, now ev (sourced in 1a.1);
  - γ_e, now struct in both variants.

### 3.2 Struct constants (robustness-swept, ±50%)

All values are filled (R2 recount). "Pattern-defining" constants are swept but excluded from the effective count.

| Constant | Value | Pattern-defining? |
|---|---|---|
| χ* (coerced cut-off) | 0.5 | |
| take-off thresholds | 50% market-allocated land; 25% wage share; X = 50 consecutive years | yes |
| halt duration | 50 years | yes |
| restraint window | 100 years | yes |
| viability floor | 20% | yes |
| H4 cut-offs | 5% / 30% | yes |
| N_init | 200 | |
| lords per 100 households | 1 | |
| plots per household at t = 0 | 3 | |
| r_pc (p_c lattice radius) | 3 cells | |
| r0 (resistance offset, units of F_l per tenant per unit S_v) | 1.0 | |
| w* (withholding trigger above custom) | 0.10 | |
| custom_lag (years for a levy step to become custom) | 20 | |
| H_her | 30 years | |
| h_s (hunger shortening of H) | 0.5 | |
| h_arb (arbitrary-fixity shortening of H) | 0.5 | |
| κ_min* (target for a0_min) | 0.05 | |
| dues-step size | 0.05 of current dues | |
| s_min (price-update floor, share of mean supply S̄) | 0.05 | |
| c_max (max price change per session) | 0.25 | |
| γ_e | 0.5 | |
| K_bid (bidders sampled per plot) | 10 | |
| min bidders for a competitive lease | 2 | |
| w_max (plots won per household per year) | 1 | |
| h*_min (minimum niche, share of h*) | 0.5 | |
| ρ_sale (discount rate for free-holding sales) | median δ_h | |
| plague regime switch (years since pandemic to quiet regime) | 150 | |
| bootstrap level | 95% | yes |

### 3.3 Evidenced (ev)
111 values in 1a-core (113 in 1a-HH; the count grew because corner pairs and holding classes are separate records), each with a source and a prior width, gathered in Bundle 1a.1 (SRC-A, SRC-D). Of these, 46 are C-tagged and 58 span more than ×2, which puts the effective count at about 88 (core) and 91 (HH). That is why the ceiling sits on fr. They are held in `terra2/register.py` with source, confidence tag (A/B/C) and range. **C-tagged** (argued, no source found) values are flagged in the register; the list of C-tagged items is in SRC-A and SRC-D "Flags". Added in v1.2: base N supply b_N, winter/spring crop split, F_l(0) prior, lord maintenance, enclosure-year prior, share of English customary land on arbitrary fines, serf share of villein land, landless share at t = 0. Groups:
- sub-windows and labour-days;
- **plot-area distribution and initial holdings** (RV-f13);
- quality distribution;
- **initial dues magnitudes** by type;
- S_v(0) and C_l priors (the same in both corners);
- frontier stock;
- θ_a;
- default rate;
- m0 and m1;
- leaching and erosion;
- a_f, a_m, a_l, Y_max;
- weather;
- basket and second-good share;
- herd and fodder;
- wool;
- vital schedules;
- plague;
- recipes and seed;
- land-use lags;
- status weights and c_court;
- s_enc;
- the π_t drift prior;
- the lease-term distribution;
- storage spoilage.

### 3.4 Prior corners
Corners differ in **tenure structure, dues type and inheritance**. S_v and C_l priors are the same in both, so the comparison tests property relations, not village or lord strength. Draft 3's switch-off ("equalise tenure, demesne and C_l") is kept as the H4 switch-off (RV coverage).

| Corner | Demesne | Customary | Fixity | Free | Dues type | Partible | Source |
|---|---|---|---|---|---|---|---|
| French-type | 10-12% | 85-90% cens | fixed | remainder | mostly nominal fixed | high | B82 pp. 243, 247, 294; B76 p. 58 |
| English-type | ≈ 33% | ≈ 33% villein | arbitrary (entry fines at will) | ≈ 33% (inferred remainder, flagged) | mixed | lower | B82 p. 294; B76 p. 47 (n. 76 controversy) |

Sourced detail (SRC-D): England demesne ≈ ⅓, villein ≈ ⅓, free ≈ ⅓ (B82 pp. 247, 294; Campbell 2005 cross-check: tenanted land split roughly equally); northern France demesne ≈ 10%, cens 85-90%, fixed by 1250-1300 (B82 p. 243). Dues share of villein output: England 0.30 (0.15-0.50), France 0.10 (0.05-0.15). Initial villein holding classes: 22 / 31 / 47% (virgate+, half to one virgate, under half; Kanzaka via Bekar & Reed).

**Prior-width rule (RV-8).** Sourced fr use their documented range. Unsourced fr use ±50% around a centre set in Bundle 1a.1 from a short documented argument, recorded before any run. Rate-based [H] patterns are also reported at ×0.5 and ×2 width.

---

## 4. Patterns (pre-registered)

### Definitions (RV-1)
- **Take-off is defined on outcomes only.** A region has taken off when **market-allocated land is ≥ 50% of farmland** and the **non-kin wage share of agricultural labour-days is ≥ 25%**, both holding in each of X = 50 consecutive years. κ is *reported* but is **not part of the classifier**.
  - **Market-allocated land (R2-N2)** = plots on competitive leases + free holdings last acquired by purchase + demesne in hand worked mainly (> 50% of its labour-days) by hired labour. Demesne worked by labour services, customary and serf plots, and negotiated leases are not market-allocated.
  - **Wage share denominator (R2-N2)** = all agricultural labour-days worked in the year (own-plot, hired, labour services, demesne), excluding second-good work. Numerator = days hired from outside the employing household.
  - In arms (d) and (a)+(d), take-off is also computed on the **non-dispossessed subset**: plots not converted by the event, and households that held none of them.
  - **Reachability [U] (R2-N2):** in a constructed world with every customary plot converted and enough bidders, the classifier must fire; with every plot customary, it must not.
- **Halted:** take-off reached, then *either* threshold falls below its level for ≥ 50 consecutive years.
- **Restrained:** take-off reached, with the competitive-land share's 100-year linear trend not significantly above zero (RV-f, halt and restrain).
- **Viability:** population ≥ 20% of t = 0, no negative stocks, ledgers closed. **Rates are reported both unconditionally and conditional on viability** (RV-8). The first variable to hit a bound is logged.
- **Sampling margin:** paired CRN difference with a 95% bootstrap CI excluding 0. **N_init = 200 per corner per arm** (400 for H6).

### Arms and experiments
- **Arms:** (L), (a), (d), (a)+(d), as in §1.8. Arm (0) is a unit check only.
- **E-BP:** the pure-Brenner arm. **E-OP:** the opportunist rival. Both are reported, not counted.

### Nulls (RV-4)
- **N-1, emergence:** each season, permute the *triples* (σ_i, p_c,i, d_i) across households. Each local p_c is a per-household value, so permuting breaks the loop where p_c feeds κ, which feeds bids, which feed p_c.
- **N-1b, clamped κ (R2-N7):** every κ_i is set each year to the population mean κ. This removes sorting *and* the response of individuals to their own σ, p_c and d, while keeping the number of bidders. The expected effect size of N-1 and N-1b is reported with its CI.
- **N-2, allocation:** competitive leases go to a random eligible household at the second-highest bid's rent. Used by **H7**.

### Independent [H] patterns

| ID | Pattern | Fails if | Switch-off / null |
|---|---|---|---|
| **H1 KG-a** | English-type corner: take-off rate (a) > (L), paired CI excluding 0, **and** (a)'s rate above the upper 95% bound of (a) under N-1 and under N-1b | any clause fails | arm (L); N-1; N-1b |
| **H2 KG-ad** | (i) Spill-over: under (a)+(d), take-off on the non-dispossessed subset exceeds the same subset under (d) alone (both now have leasing via arm L, so (i) is not trivial). (ii) Interaction I = [(a)+(d) − (L)] − [(a) − (L)] − [(d) − (L)] is reported with its CI. **Pre-registered sign: I > 0** (dispossession supplies the bidders that route (a) needs); a congestion effect would give I < 0, which counts as a fail | (i) fails or I ≤ 0 | arm (L) |
| **H3 KE** | Mediator: start from κ_min. Freezing σ_i at its t = 0 value removes ≥ 50% of the mean rise in κ by year 300; freezing p_c removes < 50% | either clause fails | per-input freezing |
| **H4 PC** | Paired seeds, **route (a)**: take-off < 5% (French-type) and > 30% (English-type), unconditional and viable-conditional, at the baseline width and at ×0.5/×2 | French-type ≥ 5% or English-type ≤ 30% at baseline | equalise tenure, demesne and fixity |
| **H5 VD** | Group Sobol index (Jansen estimator, base N = 128, 10 seeds per point, bootstrap CI; ev priors sampled as extra groups) of the **route-and-κ group** {a0-a3, θ_χ, θ_rev} > the **power group** {S_v(0), g_s, δ_s, C_l prior, β_b, c_C}, and both > a random group of 6 fr (R2-N10) | power group ≥ route-and-κ group, or either ≤ random group | — |
| **H6 SC** | 2×2 (route (a) vs arm (L) × soil live/frozen), paired CRN, N = 400. Take-off rate difference between soil arms has a CI within **±8 percentage points** (power stated: the worst-case CI half-width at N = 400 is ≈ 7 points; R2-N19); cycle-amplitude difference has a CI excluding 0 | either clause fails | freeze N |
| **H7 HS** | Holdings measured **relative to the subsistence holding** h* (the area that covers the basket at the region's mean quality *at the time of measurement*), so the test is scale-free (RV-f7). At the population peak, more than half of holdings are < h*. After a plague shock under (a) in the English-type corner, the share ≥ 1.8 h* rises within 100 years **by more than under (L)** (R2-N14) (Chippenham shape: half-virgate ≈ 15 acres; 22 of 42 holdings ≥ 27 acres by 1540; B82 p. 305). **Under N-2 (random allocation) the rise must be no larger than under (L)** | no excess rise under (a), or an excess rise under N-2 | arm (L); N-2 |
| **H8 KL** | Realised transaction-price response to harvest deficit, *with storage release*. Elasticity > 1 and convex **only when** carried-over stocks are below their median. When stocks are above the median, the response is pre-registered to be dampened: elasticity < 1 for deficits ≤ 10% (RV-6). Shape check against the King-Davenant table (**verified**: shortfalls of 0.1-0.5 raise price by 0.3, 0.8, 1.6, 2.8, 4.5; Davenant 1699, in Whitworth 1771 vol. II pp. 224-5; SRC-D), compared with the **low-stock** subsample. Pre-registered to hold only for λ_p in its prior range; reported as a diagnostic of that range (R2-N12) | dampening absent, or convexity absent at low stocks | stocks unlimited |
| **H11 RW** | Rent/wage ratio, base = the first take-off year of each run: in the English-type corner under (a), the ratio of competitive rent per acre to the nominal day wage rises **≥ ×2** within 250 years (England 1540s-1770s: Clark's rents per acre ×8.4-9.4, farm wages ×3.0, ratio ≈ ×3, range 2.5-6; SRC-D, correcting LEV p. 90's ×20). In the French-type corner, over a 250-year window from its peak market-allocated share, the ratio rises **< ×1.5** | English-type rise < ×2, or French-type rise ≥ ×1.5 | arm (L) |

**Margin pattern:**
- **H9 CL:** the colonisation share of land added peaks *before* the subdivision peak. Fails if it peaks at or after. Counted at 0.5, because the finite frontier contributes.

**1a-HH adds:**
- **H10 HHS:** mean household size within 4.4-5.1 persons in the **peasant-dominated phase** (years in which market-allocated land < 25%), compared with Laslett's English mean of "4.75 or a little below" (**verified** from Laslett 1969; provincial parishes 4.7; SRC-D). Initial sizes come from the burn-in (§1.1), not from a target. Counted **0.5**, because Laslett and the Levine input schedules belong to the same demographic literature (R2-H10). Fails outside the band.

**Count (R2).**
- 1a-core: H1, H2, H4, H5, H6, H7 are independent (6). H3, H8, H9 and H11 count 0.5 each (2). **Total 8.0; 7.5 without H11.** This sits exactly at the ≥ 8 floor, with no slack; it is reported both ways, and a failure of the floor is itself reported, not fixed after the look.
- 1a-HH: + H10 at 0.5 = **8.5**.

### [T] calibration targets
- **F1:** cycle shape. Amplitude trough/peak ≈ 0.4 only with plague on.
- **P-2:** median peak-to-peak interval 250-400 years, coefficient of variation reported. Rests on one plague-driven observation.
- Soil timescales are fixed from priors *before* F1 is tuned.

### [U] unit checks (every build, responsible rule named)

| Check | Responsible rule |
|---|---|
| KG-0: zero take-off in arm (0) | §1.8 |
| Reachability: classifier fires in a constructed converted world and not in an all-customary one | §4 definitions |
| Stub swap: replacing the 1a.2 wage/price stub with the market leaves the physical ledgers closed | §1.3 |
| P-1 cells missing a condition | I9 |
| N3 | E1a |
| N9 | B6h |
| N10 | B6f |
| TS | §1.5 |
| N4 idle-time part | L2 |
| F2 extraction dependence | E2 |
| six ledger identities | — |
| arm isolation (the add-on touches only plot status) | — |
| UA-rescaling invariance | — |
| seed determinism | — |

### Diagnostics
- **Ceiling (D3, RV-6):** peak density at crisis, regressed on soil N, herd and extraction share.
- **Landless decomposition (EQ-3):** IC−OC by cause (arrears exit, subdivision, enclosure), B−D, IM−OM.
- **Take-off, halt and restraint report (EQ-4):** with the mechanism active at reversal.
- **Rent elasticity to bidder count (R2-N8).**
- **Effective count** from the pre-freeze screen (§3).
- **Event log and standard plot (EQ-5):**
  - nominal grain and second-good prices;
  - nominal and real wage;
  - rent/wage ratio;
  - output per head;
  - population;
  - event markers.
- **E-BP and E-OP comparisons.**
- **Realised κ mix.**
- **Count of distinct outcome classes** (draft 3 §2.2).

---

## 5. Software layout
Repository **`k0ro8e1/TERRA2`** (user decision 28 Nov), package `terra2/` inside it. The parked `terra/` stays where it is.

| Module | Contents |
|---|---|
| `register.py` | fr, ev, struct and diag records, with value, prior, source, stage, Y/R and affected patterns. It **generates the counts**, including the effective count. A lint fails on any bare literal outside the register |
| `state.py` | Structure-of-arrays state on a plot lattice; numba-ready |
| `ledgers.py` | L1-L6 with relative tolerance |
| `_jit.py` | numba decorator with a plain-Python fallback |
| `soil.py`, `herd.py`, `weather.py`, `plague.py` | — |
| `demography.py` / `demography_hh.py` | — |
| `tenure.py` | Status, fixity and rule records |
| `lords.py` | Option ranking, χ_l selection, binding |
| `kappa.py` | Local p_c, σ fixed point, selection, B2p |
| `household_rules.py` | — |
| `leases.py` | Second-price bidding, N-2 hook |
| `enclosure.py` | Add-on |
| `market.py` | Call market, labour posting, index, P_t |
| `resistance.py` | Withholding, flight |
| `observe.py` | Outcome classifier, H1-H11, diagnostics, plots |
| `experiments.py` | Arms, nulls, corners, mediator, 2×2, grouped Sobol and Morris (adaptive), width sweeps, struct sweeps, 4N check |
| `protocol.py` | Freeze hash, look budget, exploratory flag |
| `tests/` | — |

**Performance (R2 feasibility).** Numba 0.68 is installed in the build environment and is used for the few loops that do not vectorise (auctions, rationing, demography in 1a-HH), through a decorator that falls back to plain Python/numpy when numba is absent, so the code runs anywhere. Everything else is vectorised numpy on structure-of-arrays state: rule sets are masks, random numbers are drawn in batches per year, p_c uses a summed-area table, the top two bids use `np.partition`, ledgers are a handful of reductions per quarter and the event log is preallocated. JIT compile time is cached and excluded from the 2-minute budget.

**Compute budget.** Screening runs use 600 years, N = 1,000 and 100 draws. Each experiment in `experiments.py` declares its CPU-hour budget before it runs; the total stays within §1.1's ≈ 450 CPU-hours.

---

## 6. Bundles

| Bundle | Contents | Done when |
|---|---|---|
| **1a.1 Sources and skeleton** | Sub-agent research brief: source every ev; set and justify the centres of unsourced fr; verify King's table and Laslett's 4.75; Chippenham; π_t prior; plot and holding distributions. Register, state, ledgers, lint, test scaffold | Every ev sourced or C-tagged with an argued centre; register counts generated; ledgers close on an empty world |
| **1a.2 Physical world and demography** | No lords; wage/price stub | F1 shape visible; N3, N10 and the N4 idle-time part [U] pass; ≤ 30 s at N |
| **1a.3 Lords, dues, tenure (status × fixity), enforcement, binding, resistance, flight, UA and P_t** | — | TS [U]; real dues erode under P_t; withholding and flight logged |
| **1a.4 κ (local p_c), rule sets, leases (second-price), market (posted price, labour), arms (L), (0), route (a), (d) add-on** | — | KG-0 and reachability [U]; stub swap; arm isolation; market closes; rent/wage defined in every window |
| **1a.5 Observation, nulls, experiments, protocol** | Outcome classifier; N-1/N-1b/N-2; all §4 code written before any [H] run. Then the pre-freeze screen (effective count), calibrate F1/P-2, freeze, one confirmatory pass of H1-H9 and H11, struct and width sweeps, report | — |
| **1a.6 HH variant** | — | fr ≤ 40; H10; HH comparison reported; frozen 1a decided by J1 |

**Stage 1a is done when:**
1. The generated register shows fr ≤ 40, with the ev, struct and effective counts reported.
2. All [U] checks pass on every build.
3. A run takes ≤ 2 minutes at N over 1,200 years, excluding JIT.
4. H1-H9 and H11 (plus H10 if HH) have each had one confirmatory run on the frozen set, and the full pass/fail record is published.
5. The F1/P-2 calibration is documented.
6. The diagnostics and the standard plot are produced.
7. `terra-phase-review` has been run on the code, and its findings are resolved or recorded.

---

## 7. Decisions and proposals recorded (RV-9)

**User decision:** the hex map is the Stage 4 spatial layer, using the parked Phase 3 design: hex cells, clustered random fields, rivers and coasts, and a transport graph with congestion. This amends draft 3 §12 ("a grid").

**Spec decisions (within the 1a remit; draft 3 to be amended to match):**
- War and office move to 2a.
- The 4N check is exempt from the time budget.
- C_l is constant within a run at 1a.
- γ_e is struct.

**User decisions (28 Nov):**
- **Adopted:** arm (0) is replaced as the baseline by arm (L), which allows competitive leasing (§1.8).
- **Adopted:** the ceiling of 40 applies to fr only; the effective count is reported (§3).
- **Adopted:** the code is built in the GitHub repo `k0ro8e1/TERRA2`.
- **Adopted:** split Stage 4 into 4a (map and transport) and 4b (states and money).
- **Adopted:** the Elbe gradient experiment (EQ-1). The variable is a spatial gradient in the bundle of colonial settlement, density and Baltic water access. It has three settings: off, as documented, and exaggerated. It is run from Stages 2 and 4, with a geography-versus-institutions variance decomposition.
- **Deferred to Stage 4 planning:** whether the state-formation knockout grid adds Ertman and Spruyt to Tilly, NWW, AJR, Brenner and Ostrom (EQ-2).
