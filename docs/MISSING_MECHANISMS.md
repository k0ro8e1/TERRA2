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
| **Seigneurial reaction** | Labour services and villein status reasserted after 1349. Entry fines, heriots and merchet raised; in the model, succession fines are fixed. | W, F2, flight |
| **Church tithe (≈10% of gross produce)** | A large, steady extraction the model lacks. It cuts surplus and makes low-productivity worlds harder to sustain. | V, S, F2 |
| **Royal taxation** (lay subsidies, purveyance, poll taxes 1377–81) | A second extraction channel, paid in coin, so it forces grain sales. Wartime timing. | V, S, money |
| **Collective resistance** (1381) and lords' cohesion acting through the state | Turns the fixed cohesion C_l into an outcome: the Statute and the revolt are its two sides. | W, flight |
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
| **Less intensive husbandry** | `total_days_acre` is fixed: fewer weedings or less carting cannot trade yield for labour when wages are high. | W |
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
| **Age structure** (individual ages, not categories) | Marriage-age distributions, age-specific mortality and fertility; removes the exponential-waiting artefacts. | M, B, T |
| **Age-selective plague** (e.g. 1361's "children's plague") | Recurrences that strike the young cut replacement far more than their crude toll. | T |
| **Other disease** (the 15th-century high-mortality regime: sweating sickness, tuberculosis, dysentery) | Hatcher's argument that mortality, not fertility, kept population low. | T, W |
| **Rural-to-urban migration of the young** | Drains candidates for marriage. | M, T |
| **Livestock disease** (murrain 1319–21) and climate shocks (the Great Famine 1315–22) | Correlated harvest and herd crises. | V, T |
| **Climate trend** | Weather is stationary; there is no 14th-century deterioration or early Little Ice Age. | V, T |
| **Retreat from marginal land** | Worst-quality land abandoned first, and settlements deserted. | V, T |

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
