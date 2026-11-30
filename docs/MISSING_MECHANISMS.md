# Mechanisms not in Stage 1a that bear on current issues (noted 2026-11-30; none implemented)

Current issues these bear on:
- **(W)** grain wages rise about 5.6× after the plague;
- **(V)** worlds viable below the sourced harvest:seed range (2–2.9);
- **(S)** large grain stocks and spoilage among big holders;
- **(M)** pre-plague marriage age varies widely (IQR 22–28);
- **(B)** the burn-in loses about half the starting population;
- **(T)** a wide lower tail of plague troughs;
- **(L)** the landless almost vanish after the plague;
- **(F2)** extraction no longer lowers density.

## Verification against the code (2026-11-30, `audit-fixes` state)
Every item below was checked by searching and reading the code. Five were overstated and are corrected in
place.

| Item | Verdict | What the code actually has |
|---|---|---|
| Ages | **Partly present** | People are counts by category (children, candidates, celibates, adults), not individuals with ages. Each household carries couple-level timing: `formed` (year of marriage) and `fec_until` (end of fecundity). Fertile against post-fertile adults have different hazards, and child mortality is separate. Individual ages ("persons age") are specified only for the **1a-HH variant (bundle 1a.6), which has not been built**. |
| Age-selective plague | **Absent, but categories would allow it** | Plague mortality applies one rate to every category (`model._demography`, `kill`). A child-heavy outbreak like 1361 needs only per-category plague rates, not full ages. |
| Lighter husbandry | **Overstated: partly present** | The labour required per acre is fixed. But "rest" work (weeding, carting) is hired only while its marginal value covers the wage (`labour_session`, `mv_rest`), and undone rest work costs π_w of the crop. So high wages already cut hired cultivation effort. What is missing: own labour always does the full work, and nothing changes the method. |
| Retreat from marginal land | **Partly present** | Plots have three quality classes. In the leasing arms, since D-6, bids and surrender value land by quality, so poor plots are let cheapest and given up first. Customary allocation and arm 0 pick vacant plots without regard to quality, and nothing deserts settlements. |
| Seigneurial reaction | **Partly present** | Lords can levy higher dues, coerce, re-bind lost tenants to serf status (`_binding`, after flight) and charge arbitrary succession fines (`fine_mult_arb`). What is missing is a reaction tied to labour scarcity or wages, such as reimposing labour services or restricting movement. |
| Collective resistance | **Partly present** | Withholding is collective at estate level: a whole estate withholds together with probability S_v. What is missing is region-wide revolt and any feedback to enforcement. |
| Manorial courts | **Partly present** | A court can block conversions (`c_court`). There are no bylaws on hiring, gleaning or debt. |
| Technical change | **Partly present** | Lords can improve demesne soil (L-improve, +N) and peasants choose manuring effort. There are no new rotations, legumes or convertible husbandry. |
| Grain for fodder | **Partly present** | Horses eat oats (`fodder` flow). Grain does not go to fattening or brewing. |
| Lenders with identity | **Partly present** | Lords lend their unspent surplus (D-3), but through an anonymous pool. There is no lender-borrower tie and no mortgage. |
| Leisure and effort | **Partly present** | Since D-6, households that are not short of food cap slack work at Clark's by-employment days, and peak supply has a reservation wage. There is no backward-bending response to the wage itself. |
| Peasant land market | **Partly present** | Leases are auctioned among peasants (a rental market). Freehold sales happen only in distress. |
| Lords' service hiring | **Partly present** | Since D-6, lords' outlays pay for service days. There are no live-in annual servants. |
| Wage measure | **Confirmed** | `wage_real` is `m.wage`, the wage in **grain per day** (`model.py:1060`). It is not deflated by a basket that includes the composite. |
| Statute of Labourers | **Absent** | No wage ceiling, compulsion or mobility limit anywhere; the wage changes only in `labour_session`. |
| Arable-to-pasture conversion | **Absent** | `P.use` is set at the start (`model.py:168`) and changed only by colonisation (waste to arable, `lords.py:536`). |
| Tithe; royal taxation; towns; coin and money; ale and brewing; diet shift; two sexes; servants in husbandry; other diseases; climate trend; livestock disease; poor relief and alms; storage markets; regional mobility (except the off-by-default valve) | **Absent** | There is no code for any of these. A search for each term finds nothing relevant. |

## Checked in the code (the two the user raised)
- **No wage suppression.** Wages move only by excess demand in `market.labour_session`, with the mean
  reservation wage as the floor. Lords' coercive stock F and cohesion C_l act on dues, flight and binding, never
  on wages or labourers' mobility.
- **No switch to pasture.**
  - Land use is fixed at the start (`model.py:168`: arable or pasture by `arable_share`).
  - Enclosure (`lords._enclosure`) changes tenure, not use. So the one route the history points to, sheep on
    enclosed land, is missing even in the enclosure arm.
  - Nothing compares a plot's value as arable (net crop less labour at the wage) with its value as pasture
    (wool at the composite price less herding labour).
  - Labour demand therefore cannot fall when labour is dear except through land going vacant.

## Institutions and the state
| Mechanism | What it would do | Bears on |
|---|---|---|
| **Ordinance (1349) and Statute (1351) of Labourers** | Wages capped at pre-plague rates, compulsion to work, limits on leaving a master. Enforced by justices, so imperfectly; evasion ran through perquisites and payment in kind. Lords' collective action through the state. | W, L |
| **Seigneurial reaction to labour scarcity** (levy, coercion, re-binding and arbitrary fines exist) | Labour services and villein restrictions reimposed **in response to wages and labour shortage**, and merchet. | W, F2, flight |
| **Church tithe (≈10% of gross produce)** | A large, steady extraction the model lacks. It cuts surplus and makes low-productivity worlds harder to sustain. | V, S, F2 |
| **Royal taxation** (lay subsidies, purveyance, poll taxes 1377–81) | A second extraction channel, paid in coin, so it forces grain sales. Wartime timing. | V, S, money |
| **Region-wide revolt** (1381) and lords' cohesion acting through the state (estate-level collective withholding exists) | Turns the fixed cohesion C_l into an outcome: the Statute and the revolt are its two sides. | W, flight |
| **Manorial bylaws and courts** | Limits on hiring outsiders, gleaning rules, enforcement of debt and contracts. | W, credit |
| **Poor relief and alms** (parish, monastic, guild) | A channel from surplus to the destitute other than the market. | S, T |

## Markets and money
| Mechanism | What it would do | Bears on |
|---|---|---|
| **Money wages and sticky money prices** | Wages were paid and capped in coin. The grain price fell after 1349, so grain wages rose more than money wages. **The model's 5.6× is a grain wage: compare like with like** (a consumption-basket real wage) before treating it as an overshoot. | W (measurement) |
| **Coin supply** (the 15th-century bullion famine) | Money scarcity depresses prices and wages; P_t is currently exogenous. | W, prices |
| **Ale and brewing; grain for fodder and fattening** | A large demand for grain beyond bread that rises with income. It absorbs surplus and puts a floor under the grain price. | S, W |
| **Diet shift toward meat and dairy** | After the plague, demand moves toward land-intensive food, so land per person rises without famine. | S, W, T |
| **Arable-to-pasture conversion by relative returns** | Peasants and lords shift to sheep and wool when grain is cheap and labour dear; a pasture holding needs few workers. Only the enclosure arm does this now. | W, L |
| **External trade** (wool exports, inter-regional grain) | The outside price bounds the island's prices and gives grain and wool an outlet. Only the trade valve exists. | S, W, V |
| **Towns** (urban demand, urban labour market, the urban graveyard) | Absorb surplus labour and food, supply manufactures, and act as a migration sink. | W, L, T, B |
| **Labour mobility between regions** | An outside option for labourers in labour-short places: raises wages and flight, and drains labour. | W, flight |
| **Peasant land market** (voluntary transfers, engrossing, debt-driven sales) | Land sold for reasons other than starvation; consolidation of holdings; credit tied to land. | L, S |
| **Storage markets** (regrators, intertemporal price smoothing) | Stocks moved across years by price expectations rather than spoiled. | S |

## Within farming
| Mechanism | What it would do | Bears on |
|---|---|---|
| **Own-labour intensity and method** | Hired rest work already responds to the wage (see verification). Own labour always does the full requirement, and the method never changes. | W |
| **Rigid labour calendar** | Cloth is made only in the slack quarter, so labour cannot move between field and craft when pc/pg is high. | W, S |
| **Technical change** (legumes, convertible husbandry, better rotations) | No new techniques; they matter later for the take-off classifier. | V |
| **Lenders with identity** (lords, the church, mortgages) | The loan pool is anonymous and pooled; credit tied to land is absent. | S, L |

## Labour and household
| Mechanism | What it would do | Bears on |
|---|---|---|
| **Servants in husbandry** (annual live-in contracts for the young unmarried) | Links marriage timing to the labour market. It moderates day wages and absorbs the landless young; this is Voigtländer and Voth's channel, though contested. | W, M, L |
| **Two sexes and women's work** | Female wages and employment; sex ratios in the marriage market. | M, W |
| **Leisure and work effort** (backward-bending labour supply) | After the plague, labourers may take higher wages as fewer days worked. | W |
| **Annual or customary contracts** against the spot day wage | Wage stickiness and labour hoarding by employers. | W |

## Demography and environment
| Mechanism | What it would do | Bears on |
|---|---|---|
| **Individual ages** (specified for 1a-HH, not built) | Marriage-age distributions and age-specific rates; removes the exponential-waiting artefacts. The core has categories and couple-level timing only. | M, B, T |
| **Age-selective plague** (e.g. 1361's "children's plague") | Recurrences that strike the young cut replacement far more than their crude toll. **Possible without full ages:** per-category plague rates. | T |
| **Other disease** (the 15th-century high-mortality regime: sweating sickness, tuberculosis, dysentery) | Hatcher's argument that mortality, not fertility, kept population low. | T, W |
| **Rural-to-urban migration of the young** | Drains candidates for marriage. | M, T |
| **Livestock disease** (murrain 1319–21) and climate shocks (the Great Famine 1315–22) | Correlated harvest and herd crises. | V, T |
| **Climate trend** | Weather is stationary; there is no 14th-century deterioration or early Little Ice Age. | V, T |
| **Retreat from marginal land** (partly present in the leasing arms) | Worst-quality land abandoned first under all tenures, and settlements deserted. | V, T |

## Also not mechanisms but matter
- **Initial conditions (B).** The starting density is set by household count, not by carrying capacity, so the
  burn-in sheds about half the population. The starting state should come from the settled demography.

## Suggested priority (when implementation resumes)
1. **Tithe and royal taxation.** Large missing extraction, sourced and simple; tests V and F2.
2. **Statute of Labourers with imperfect enforcement.** The user's point; tests W, and can only be judged once
   the wage measure is put on a consumption basket.
3. **Ale and fodder demand for grain, with arable-to-pasture conversion.** Absorbs S and moderates W.
4. **Servants in husbandry, with two sexes.** Addresses M and W together.
5. **Towns and inter-regional mobility.** The island's largest missing sink.

---

## Update after D-13: low viability (noted 2026-11-30, none implemented)
State: branch `towns-migration`. Several items above are now built: the real-wage metric (D-7), tithe and church
(D-8), taxation (D-9), pastoral conversion (D-10), ale and fattening (D-11), two sexes and servants (D-12), and
towns with closed internal migration (D-13). The early wage rise is set aside here (Statute of Labourers,
seigneurial reaction, money). These are the remaining likely causes of low viability. Figures are from centre
seed 0.

### Measured symptoms
- **22–26% of the harvest spoils.** Lords hold 73–165k bu and peasants 80–150k bu.
- **Unused wool accumulates:** about 2,300 kg after the plague.
- **The town does sell the composite.** pc/pg fell from 28–55 (D-6) to about 21. But the town buys no inputs and
  produces only the one composite.
- **The town pulls people in.** Its output per worker is 50–90% above rural income per worker, so it draws
  migrants into a population whose deaths exceed its births.

### Productivity check (is each activity within sourced bounds?)
| Activity | Model | Verdict |
|---|---|---|
| Grain | yield:seed ≈ 4.8; ≈ 13 bu/acre gross | upper end of the sourced range |
| Composite | 115 days per broadcloth-equivalent (sourced 70–200); town technique = rural (`urban_prod` 1.0, C) | plausible; no urban specialisation gain |
| Composite per head | ≈ 0.4–0.5 broadcloth-equivalents a year | not calibrated (the composite is a catch-all) |
| Wool | 0.64 kg/fleece (B); 1 sheep/acre (C, not found) | partly sourced |
| Wool use | only own wool in slack time; lords' wool by hired slack labour; the town uses none | **broken**: wool piles up |
| Cattle | draught, culling and fattening only | **no dairy** (milk, butter, cheese), so pasture is undervalued (≈ all convertible pasture is ploughed before the plague) |
| Brewing | grain turned into ale with no labour and no product | **brewing as an industry is missing** (a major by-employment, much of it women's) |
| Storage | `spoilage` 8%/yr (C, FAO analogue) | the rate is plausible; the **stocks** are not |

### Mechanisms to add
1. **An external market (exogenous; the region becomes an open system).** The model is one region, so trade
   beyond it has to be supposed: outside prices and quantities given, not modelled. Suggested form:
   - exogenous world prices for grain, wool, the composite and imports (wine, salt, iron, fish), with a
     transport and transaction cost wedge (`trade_cost`) on each side;
   - surplus grain and wool sell out at the world price less the wedge; imports are bought at the world price
     plus the wedge;
   - prices inside the region are bounded by the export and import parity prices: the price band;
   - world prices follow an exogenous path (trend plus shocks), so shocks such as wool price swings, war
     disruption or bullion scarcity come in from outside;
   - the current `trade_valve` is the crude version: one price, cloth for grain only, off by default. This
     replaces it.
   - **Bears on:** spoilage (S), viability (V), wool piling up, wages (W), and the price level P_t, which could
     come from the world price instead of being exogenous by assumption.
2. **A wool market and urban cloth-making.**
   - Wool is sold, at a price, to whoever makes the composite. The town buys wool and saves composite labour
     (D-1's `wool_saving` applied to urban production), so pasture feeds town industry.
   - Wool also leaves through the external market (the wool export trade).
   - **Bears on:** wool piling up, pasture value, the town's industry, and the composite price.
3. **Several goods instead of one composite.**
   - At least: cloth (made from wool), ale (malt and labour; brewing as paid work), building and services, and
     imports.
   - Lords' consumption by income across these goods. D-3 spends all surplus on the composite, but the
     composite market cannot absorb it, so lords' grain rots.
   - **Bears on:** spoilage, lords' surplus, town employment, and women's work.
4. **Dairy.**
   - Cows and ewes yield milk products, eaten and sold. This roughly doubles the food value of pasture relative
     to meat alone.
   - **Bears on:** the pre-plague arable share (≈ 0.99, against Broadberry's 0.55), food per acre, and women's
     work (dairying and service, D-12).
5. **Brewing as an industry.**
   - Ale needs malt (a malting loss) and labour. It is sold by brewers (rural alewives, urban brewers), so ale
     demand (D-11) becomes employment and income, not only grain use.
6. **Urban specialisation and town demand.**
   - `urban_prod`, `urban_excess_death` and `mig_resp` are C. Town size runs high (0.21–0.28 before the plague,
     against ≈ 0.15).
   - Towns also demanded food other than grain (meat, dairy, fuel).
7. **Year-round rural employment.**
   - Day labour is hired only at peaks; slack-season hiring is limited to lords' wool work and service outlays.
     Hedging, ditching, carting, building and dairy work are absent, so landless income between peaks is thin.

### Other causes, not mechanisms
- **Extraction that returns little.** The tithe takes 7–9% of the gross crop; alms return a tenth of it; tax
  leaves the region.
- **Joint draws of C-graded parameters.** Many poor worlds may be poor for reasons other than yields.
- **The plague prior allows outbreaks of up to 20%.** About a third of in-window worlds fall below the floor
  after the plague.
- **Initial density** is set by household count, not carrying capacity.

### Suggested order
External market (1) and wool market (2) first: together they act on spoilage, wool and prices. Then several
goods with lords' income-based demand (3), dairy (4), brewing (5), urban calibration (6) and year-round
employment (7).
