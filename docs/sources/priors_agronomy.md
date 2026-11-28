# Priors: agronomy, ecology and production (Bundle 1a.1, assignment AGRONOMY)

Region: medieval to early-modern England, with northern France where it differs.
Units: acre (0.4047 ha), bushel (wheat 27.2 kg, barley about 21.8 kg, oats about 14.5 kg), quarter = 8 bushels. 1 bu/acre of wheat = 67 kg/ha.
Quarters: Q1 Jan-Mar, Q2 Apr-Jun, Q3 Jul-Sep, Q4 Oct-Dec.

Confidence tags: A = direct measurement, B = secondary synthesis, C = inferred or analogy.
"Fetched" means I read the figure in a source this session. "Recalled" means it comes from my background knowledge of the literature and is NOT re-checked here; page numbers are then missing and the figure needs one verification pass. Recalled values are capped at B, and usually C.
">x2" means the plausible range spans more than a factor of 2, so the model counts it as effectively free.

Sources fetched this session (short names used below):
- BAHS: Kent and Norfolk demesne yields, seed and manuring, https://www.bahs.org.uk/AGHR/ARTICLES/33n1a2.pdf (the page numbers quoted are the article's own).
- ALLEN-M: Allen's open-field and Norfolk-rotation model as reproduced in Munro's lecture notes, https://www.economics.utoronto.ca/munro5/06agrarrev.pdf.
- BRK: Rothamsted Broadbalk review of the last 50 years, https://repository.rothamsted.ac.uk/download/56b75a4dc633b584907337d349b0e57754b6cd5a2b1f34da36aa576079638a85/10705409/1-s2.0-S0065211323001165-main.pdf.
- SCHN: Schneider, Oxford Nuffield WP, https://www.nuff.ox.ac.uk/economics/history/Paper90/schneider90.pdf (Winchester-estate yields, weather and legumes, Tables 7, 8, 12).
- SCHN-J: Schneider, "Persistence of harvest shocks in medieval England", J. Econ. Hist., https://www.cambridge.org/core/product/6FA43B18979CF1BFB857A9F91D1379AB/core-reader (abstract only).
- UCD: UCD working paper wp10_14, https://www.ucd.ie/t4cms/wp10_14.pdf (weather, yields, prices, mortality, 1211-1500 manors; I could not identify the authors from the fetch).
- HORSE: LSE working paper wp251, https://www.lse.ac.uk/asset-library/information/wp251.pdf (c.1290-1311 manorial horses; the author is not shown in the fetch).

---

## 1. Crop calendar, labour and plough time

| Item | Central | Prior range | Unit | Source | Conf. | >x2? | English / French |
|---|---|---|---|---|---|---|---|
| Winter corn (wheat, rye) sowing window | Sep-Oct (Q3 end to Q4) | Sep to early Nov | calendar | Recalled: Walter of Henley and Fleta (c.1280-90), as discussed by Campbell, Langdon | B | no | same in N. France |
| Spring corn (barley, oats, pulses) sowing | Mar-Apr (Q1 end to Q2) | Feb to May | calendar | Recalled: Walter of Henley; Titow, Winchester Yields (1972) | B | no | same |
| Fallow ploughing: 2-3 passes, Q2 to early Q3 | Apr-Aug | | calendar | Recalled: Langdon, Horses, Oxen and Technological Innovation (1986) | B | no | same |
| Harvest (reaping) | mid-Aug to mid-Sep (Q3) | late Jul to Oct (wetter or northern years) | calendar | Recalled: Campbell and others | B | no | France 1-3 weeks later in the north |
| Threshing | Oct-Mar (Q4 and Q1), fills the slack | | calendar | Recalled | B | no | same |
| Ploughing, light tilth (acres per team-day) | 1.0 | 0.5 (heavy clay) to 1.0 | acres/team-day | Recalled: Fleta and Henley "day's work" convention; Langdon | B- | x2 | same |
| Plough-team-days per acre sown (one ploughing) | 1.0-1.5 | 1-2 | team-days/acre | Same, plus the check in the next row | C | no | same |
| Plough-team-days per acre of arable, fallow year included | about 1.7 (fallow gets 3 passes, cropped land 1) | 1.2-2.5 | team-days/acre | Derived, see note | C | x2 | same |
| Team-days of work per year | 140-200 (oxen at the low end, horses at the high end) | | days/team/yr | Recalled: Langdon 1986 | B- | no | |
| Acres of arable per plough team | 100-150 | 80-180 | acres/team | Recalled: Domesday ploughland convention, Langdon | B- | x2 | N. France similar or a little less for oxen teams |
| Reaping and binding, grain | 0.5 acre per person-day (central) | 0.3-0.8 | acres/person-day | Recalled: Fleta; Clark on harvest tasks | C | x2 | |
| Threshing | 6-8 bu wheat, 10-14 bu barley, 12-18 bu oats per person-day | | bu/person-day | Recalled: Clark, "Productivity growth without technical change in European agriculture" (1987). Clark reports no clear rise in threshing rates from about 1250 to 1850 (fetched, no numbers) | B- | no | |
| Sowing by hand and harrowing | 3-4 acres per person-day | 2-6 | acres/person-day | Recalled; unsourced | C | x2 | |
| Total labour per acre of wheat (plough, sow, harrow, reap, bind, thresh) | about 25-30 person-days | 15-40 | person-days/acre | Derived from the rates above. Yield enters via threshing: 12 bu/acre / 7 per day = about 1.7 days | C | x2 | |
| Yield loss when work misses its window (pi_w) | 0.2-0.3 loss per 100% of the area missed | 0.05-0.6 | share of Y | NOT FOUND as a measured series. Modern analogue: drilling delay costs about 0.5%/day after the optimum. Medieval cost is higher because of the 3-4 week sowing window and shatter and rot losses at harvest | C (unsourced) | yes, free | |

Note on the team-days per acre: three passes (about 3) on one third of the arable and one pass on the rest gives (1/3)(3) + (2/3)(1) = 1.67. At 1 acre/day, a team of 100-150 acres of arable then needs 170-250 team-days, which is about 20% above the recalled capacity of 140-200 days. Mild tension; the central should be pushed toward the low end (acres per team near 100, passes near 2).

Mapping: the two sub-windows per quarter (spec s1.1) should carry these windows. Spring corn sows in late Q1 to Q2. Winter corn sows in late Q3 to Q4, which the spec does not currently have (see flags).

## 2. Yields, seed, Y_max

| Item | Central | Prior range | Unit | Source | Conf. | >x2? | English / French |
|---|---|---|---|---|---|---|---|
| Wheat yield, demesne, median land | 11-13 bu/acre (about 750-870 kg/ha) | 9-15 | bu/acre | Fetched, BAHS p. 23, 26: Kent Ebony 11.7 pre-1303, 13.1 for 1304-44; E. Norfolk average about 15; Battle Abbey (net) 9 to just over 13. ALLEN-M: modelled traditional farm 11.5 | B | no | |
| Wheat yield, poor land | 6-8 bu/acre | 5-9 | bu/acre | ALLEN-M: unmanured open-field farm 7.5 (model). Lower end of BAHS | C | | |
| Wheat yield, good, marled or well-manured land | 16-20 | 14-30 | bu/acre | Fetched, BAHS p. 23, 26: Ebony marled 16; best Norfolk estates 30+ in a good year. ALLEN-M: the heavily manured farm reaches 27.5 | B | | |
| Y_max by quality class (wheat-equivalent) | q1 poor 8 / q2 medium 12 / q3 good 18 | q1 6-9, q2 10-15, q3 15-27 | bu/acre | Derived from the three rows above. Y_max is the asymptote in Y = Y_max * N/(N+K_N); for the median soil to sit at 12 bu/acre with N/(N+K_N) around 0.6, set Y_max about 20 | C | q3 vs q1 is x3 | |
| Peasant yields relative to demesne | 0.85 | 0.7-1.0 | ratio | Recalled: Campbell, Medieval English Agrarian Economy discussion; no clean source | C | no | |
| Barley yield | 15-20 | 12-30 | bu/acre | Recalled, Titow and Campbell. BAHS gives no barley numbers | C | | |
| Oats yield | 10-16 (Battle Abbey) to 22-35 (marled, marsh) | | bu/acre | Fetched, BAHS p. 23, 26 | B | | |
| Wheat yield:seed ratio | 3.0-3.9 (central 3.4) | 2.9-4.5 | ratio | Fetched, BAHS p. 23, 26: Ebony 2.92-3.26; Eleigh and Adisham 3.5; Christ Church "just over 3"; Henley bound for gain is 3, ideal 5. Schneider's English wheat mean is about 3.6 (UCD Table 3) | B | no | N. France 3-4.5 (recalled: Slicher van Bath 1963, *Agrarian History of Western Europe*, ratios table) |
| Barley yield:seed | about 4-5, ideal 8 | 3-8 | ratio | BAHS p. 26 (ideal only). Central recalled, C | C | | |
| Oats yield:seed | 2.4-2.8 (marled up to 4.3) | 2.3-4.3 | ratio | Fetched, BAHS p. 23, 26-27 | B | no | |
| Seed per acre, wheat | 2.5-3 bu (up to 4 in Kent, Sussex and Norfolk) | 2-4 | bu/acre | Fetched, BAHS p. 25-26: Henley advice 2; Christ Church 2-2.5 outside Kent; Kent 3-4; Norfolk 4 | B | x2 | |
| Seed per acre, barley | 4 (3-6) | 3-6 | bu/acre | BAHS p. 25 | B | | |
| Seed per acre, oats | 4-5 | 2.5-8 | bu/acre | BAHS p. 25 | B | x3 | |
| Seed as a share of grain output | about 25-30% (wheat) | 20-40% | share | Derived from yield:seed 3.4 | B | | |
| Early-modern comparison: wheat yield, c.1600 | 16-20 bu/acre | | bu/acre | Recalled: Allen, "Enclosure and the Yeoman" (1992); Overton | B- | | |

Mapping: store Y_max(q) as a wheat-equivalent bu/acre (or kg/ha) triple with the quality distribution carried separately. Use yield:seed 3.4 (range 2.9-4.5) as the check that the sown-seed deduction is realistic. Seed per acre should be net of Y.

## 3. Soil nitrogen balance (kg N/ha/yr)

| Term | Central | Prior range | Source | Conf. | >x2? | Notes |
|---|---|---|---|---|---|---|
| Unmanured, unfertilised yield, long-run steady state | about 1.0 t/ha wheat (about 15 bu/acre) | 0.2-1.8 | Fetched, BRK: Broadbalk Nil plots, about 1 t/ha in 1926-67; continuous wheat 0.2-1.8 | A | | This is the best anchor for "no manure, no fallow, 150 years" and sits close to the medieval median yield of 0.75-0.9 t/ha. It supports a modest soil-exhaustion reading: yields stabilise rather than collapse |
| Total crop N uptake, Nil plot | about 30 kg N/ha | 25-35 | Fetched, BRK (1970-78) | A | no | Equals the sustained N supply for about 1.0-1.4 t/ha grain |
| Total uptake, FYM plot | about 125 kg N/ha | | Fetched, BRK (1970-78) | A | | Yield about 5.5-5.8 t/ha (modern cultivar) |
| FYM added on Broadbalk | 35 t/ha FM = about 249 kg N, 47 P, 333 K per application | | Fetched, BRK | A | | A high rate; medieval rates were far lower (see manure row) |
| N in grain | 1.4-2.6% (continuous wheat, modern); take 1.8% for medieval grain | 1.5-2.2 | Fetched, BRK for the range; 1.8 is my choice (C) | B/C | no | Offtake per tonne grain = about 18 kg N (range 14-26) |
| Offtake per unit yield (grain only) | 0.5 kg N per bushel of wheat (27.2 kg x 1.8%) | 0.4-0.6 | Derived | C | no | 12 bu/acre => 6 kg N/acre = about 15 kg N/ha in grain |
| Grain share of crop N uptake | about 70-90% | | Fetched, BRK says 90% (this looks high; other sources give about 75%). Straw N is returned as litter or manure if fed and trodden | B | no | Total uptake per ha for 0.8 t/ha grain: about 20-25 kg N |
| Atmospheric N deposition, pre-industrial | about 5-10 kg N/ha/yr | 3-15 | Fetched, BRK: about 10 in the 1880s, about 45 in the 1980s, about 10 now. Medieval value is below the 1880s value (my inference) | B/C | x3 | Deposition plus non-symbiotic fixation are what sustain the Nil plots |
| Non-symbiotic N fixation and mineralisation, background | 10-25 kg N/ha/yr | 5-35 | Inferred: Nil-plot uptake of 30 minus deposition of about 10 | C | x3 | Treat as part of a "free" base supply in the model |
| Fallow contribution, a_f | 15-30 kg N/ha per fallow year (mineralisation of the bare-tilled year, net of leaching) | 5-40 | NOT FOUND from a direct measurement. Allen's nitrogen work (Allen 2008, J. Econ. Hist. 68:182; paywalled, abstract only) uses nitrogen sources in general and says legumes gave about half of the rise in yields | C (unsourced) | x4+, free | Argument: fallow gives roughly one extra year of mineralisation (about 20-40 kg) minus bare-fallow leaching |
| Legume N, a_l (beans, peas) | 30 kg N/ha net (Allen) | 20-50 | Fetched, ALLEN-M Table 5: beans/peas 30, clover 100, sainfoin 170, alfalfa 225 kg/ha | B | no for pulses | Medieval legume share of the spring field: 10-20% (SCHN, fetched), or 20-30% at Battle Abbey (BAHS p. 30) |
| Manure N per animal per year, cattle or ox | 40-70 kg N excreted; 25-40% recovered in medieval handling | 20-100 | NOT FOUND directly. Inferred from modern excretion tables (about 70-100 kg for a cow) and handling losses | C | x3 | Recovered about 15-25 kg N per head |
| Manure N per animal, horse | similar to ox | | C | | | |
| Manure N per sheep per year | 4-8 kg N, folded about half the year | 3-10 | C | | x3 | Folding is a night-time source. Norfolk demesnes folded 24-35 acres per year (BAHS p. 23, fetched) |
| Manure N, per acre of arable | 5-15 kg N/ha/yr on average | 3-30 | Derived from the share of land manured: 10-15% of sown area per year (Kent, BAHS p. 23, fetched) times 100-150 kg N/ha when applied | C | x3 | At the Broadbalk rate of 249 kg N, 10% coverage gives 25 kg/ha average. Medieval rates per acre were lower than that rate |
| Manure and yield (Allen's model) | 0 t/acre: 7.5 bu; 0.7: 8.9; 2.0: 11.5; 4.5: 16.5; 10: 27.5 | | Fetched, ALLEN-M Table 1 | B | | About 2 bu/acre per ton, nearly linear over 0-10 t, i.e. no strong saturation in that range |
| Leaching loss, a rate on the N stock | 20-40% of the mineralised pulse in the bare-fallow year; about 10% per year of mineral N otherwise | 5-50 | C (inferred) | C | x3 | Should be seen mostly as the cost of fallow, not of cropped land |
| Erosion N loss | 1-3 kg N/ha/yr (soil loss of 0.5-2 t/ha/yr at about 0.1-0.15% N) | 0.2-10 | C | C | x3 | Small beside the other terms |
| Soil N stock, topsoil | Nil plot about 2,500-3,500 kg N/ha; FYM plot about 6,000+ | | Recalled: Rothamsted data, order of magnitude only | B- | | The Nil plots lose about 0.5-1% of the stock per year at the start and stabilise |
| Half-saturation K_N | Expressed as N supply, 40-100 kg N/ha/yr (about 1-3 times the Nil-plot supply of 30) | 30-150 | Derived from Broadbalk and Allen as a Monod fit; the model fits poorly because Broadbalk has a modern-cultivar ceiling | C | x3-5, free | In the model N is a state, so K_N should be chosen so that N*/(N*+K_N) = 0.5-0.7 at the equilibrium level on median land (this ties it to the median yield of 0.75-0.9 t/ha against Y_max of about 1.4) |

Shiel (Rothamsted soil nitrogen), Campbell on fertility, and the "soil exhaustion" debate: I did not fetch these. The only Shiel-type evidence I read is the Broadbalk Nil series, which stabilises near 1 t/ha. Treat the claim that medieval yields were held down by exhaustion as unproven in the model: the Nil series shows that a low steady state is stable, not a runaway decline.

Mapping: N' = N + a_f fallow + a_m manure + a_l legume - h yield - l N - e N. Choose the units as kg N/ha. The base supply (deposition plus background fixation) should enter as a constant of about 15-30 kg/ha/yr, not as a_f.

## 4. Weather

| Item | Central | Prior range | Source | Conf. | >x2? | Notes |
|---|---|---|---|---|---|---|
| CV of annual yield, manor level, single crop | 0.16 | 0.12-0.25 | Fetched, UCD Table 3: English wheat yields, mean 3.586, SD 0.558 (units not stated; the ratio is 0.156). Manor-level intercept SD about 0.20 | B- | no | Region-wide CV is lower because of averaging across manors and the weak correlation between crops (wheat and barley yields correlate at 0.24 in UCD) |
| Share of yield variation explained by weather | 4-16% in single-factor regressions | | Fetched, SCHN Table 12 (wheat per acre 7.3%, oats per acre 16.2%) | B | | Most variation is not weather-only, so W_t must include noise |
| Temperature effect on yield | -3.5 to -5% per 1 degree C fall in summer temperature | | Fetched, UCD (text is inconsistent between 3.5 and 5%) | B- | | |
| Rainfall effect | -5.4 to -10% per 1 SD rise in wetness | | Fetched, UCD (inconsistent figures, noted by the paper) | B- | | |
| Lag-1 autocorrelation of yields | about 0.1 (English wheat AR(1) = 0.117, R2 0.01) | 0.0-0.3 | Fetched, UCD | B | | |
| Persistence of bad harvests | A failed harvest raises the chance of the next failure by 20-30% | | Fetched, SCHN-J abstract (I read "percent"; the base rate is not given) | B | | Needs the full paper to tell percentage points from relative terms |
| Frequency of bad years | P(yield below 85% of mean) about 0.15; severe national failures (price spike above 50%) about 1 year in 12-20 | | Derived from CV 0.16 with Gaussian tails. The severe-failure rate is my C estimate | C | x2 | |
| Multi-year bad runs | Pairs about 1 per 30-40 years; three-year runs (1315-17) about 1 per 150-300 years | | C: derived from p_bad about 0.07 plus persistence of 20-30 points. With p_bad = 0.15 the same persistence gives about 2 three-year runs per century, which contradicts the record. Use the severe threshold | C | yes | Cite Campbell, Nature as Historical Protagonist (EHR 2010) and Ó Gráda, Famine (2009) as the descriptive record for 1315-17, 1437-39. Not fetched |
| Price response to harvest deficit (King-Davenant table) | 10% deficit: price +30%; 20%: +80%; 30%: +160%; 40%: +280%; 50%: +450% | | Recalled: Gregory King, as printed in Davenant (1699). I did not verify this table; the spec asks for a check | B- | | Convex. Implies a price-to-quantity elasticity of 3 at 10%, rising to 9 at 50%. UCD gives -0.8 (median yield) and -0.3 (lagged yield) for a medieval price-yield elasticity, which is far smaller; the two are not the same quantity (annual regression versus deficit) |

Mapping: W_t = exp(AR(1) with rho = 0.1-0.3 and CV 0.15) times a shock process for multi-year runs. Calibrate the run process to produce about one 3-year severe run per two centuries.

## 5. Herd

| Item | Central | Prior range | Source | Conf. | >x2? | Notes |
|---|---|---|---|---|---|---|
| Oxen per plough (demesne) | 8 (down to 4-6 later) | 4-8 | Fetched, Munro/Allen note "eight oxen or two horses" (ALLEN-M). Langdon gives teams of 6-8 oxen and mixed teams (recalled) | B | no | Peasants pooled teams of 1-4 animals |
| Horse versus ox power | 2 horses = 3 oxen | | Fetched, HORSE fn. 2 (citing Malanima) | B | | |
| Horse share of draught animals c.1300 | about 50% nationally; 75% East Anglia, 55% Home Counties | | Fetched, HORSE fn. 51, 55 (citing Langdon) | B | | English-type: more horses in the east. French-type: oxen predominate in the north (recalled, C) |
| Working life | horses 5.5-7 years | | Fetched, HORSE Table 3 / s. IV (Langdon figures) | B | | Replacement of about 15-18% per year |
| Annual replacement of draught horses | 390 of 2,284 (17%); 59 of 448 acquisitions bred internally | | Fetched, HORSE | B | | |
| Fodder, pasture or meadow per ox | 2-4 acres of pasture plus meadow | 1.5-6 | Derived, C: an animal of 450 kg eats 2% of body weight as DM = 3.3 t DM/yr; meadow hay yields about 0.5-1 t DM/acre; pasture about 0.4-0.8 t DM/acre grazed | C | x3 | NOT FOUND in a source this session |
| Fodder, grain | Oxen get little grain; horses 8-15 bu oats/yr at work | 3-20 | Recalled: Langdon; not verified | C | x3 | Oats required per horse falls with seasonal grazing |
| Feed energy, horse maintenance | DE = 1.4 + 0.03 x weight (kg) Mcal/day, which is about 15 Mcal/day at 450 kg | | Recalled: NRC Nutrient Requirements of Horses (1989) | B | | Moderate work adds 50%, heavy work doubles it |
| Manure output | 4-6 t fresh manure per animal-year of housed cattle or oxen; 1 t per sheep | | Recalled / C | C | x2 | |
| Herd recovery after culling (cattle) | 8-15 years from a 50% loss; purchases speed it up | | C: from reproduction of 0.6-0.8 calves per cow per year and 2 years to maturity. Murrain of 1319-21 is the historical case (Campbell 2010; not fetched) | C | x2 | |
| Herd recovery (sheep) | 3-5 years from a 50% loss | | C: from 0.7-0.9 lambs per ewe per year with 10-20% yearly mortality | C | | |
| Wool per sheep | 1.4 lb (0.64 kg) per fleece (260 fleeces per sack of 364 lb) | 1.0-2.0 lb | Recalled: Power, *Medieval English Wool Trade* (1941), Lloyd, Postan | B | no | Fine wool breeds and good pastures at the top; 0.5-0.9 kg |
| Sheep per acre of pasture | 1-1.5 on good pasture; 0.3-0.5 on poor, or on stubble and fallow | 0.3-2 | NOT FOUND. Derived from fodder numbers: sheep need about 1/6 of an ox's DM | C | x3-6 | |

Mapping: use the herd as "plough-days scale with oxen". One ox equals about 0.67 horses. Cull the herd when basket cover falls below theta_h. Choose a recovery growth rate of 0.10-0.20 per year for cattle and 0.25-0.35 for sheep, capped by the feed.

## 6. Land use

| Item | Central | Prior range | Source | Conf. | >x2? | English / French |
|---|---|---|---|---|---|---|
| Fallow share under the three-field system | 1/3 of arable | | Fetched, ALLEN-M (about one third of the village arable) | B | | Two-field (S. France): 1/2 |
| Fallow share, E. Norfolk and Kent intensive systems | 10-25% (fallow once every 10-12 years in E. Norfolk) | 8-33 | Fetched, BAHS p. 30 | B | x3 | English-type is more flexible; French open-field north follows a rigid three-course |
| Legume share of the spring field | 10-20% (up to 20-30% Battle Abbey) | | Fetched, SCHN; BAHS p. 30 | B | | |
| Arable as a share of agricultural land c.1300 | 50-60% | 40-65 | Recalled: Broadberry, Campbell, Klein, Overton and van Leeuwen (2015), *British Economic Growth 1270-1870*; page unverified | B- | | |
| Share of arable folded or manured per year | 10-15% | | Fetched, BAHS p. 23 (Otford, Orpington) | B | | |
| Arable to pasture lag | 1-3 years to stop ploughing; 20-30 years for the whole field to be given up | | Fetched, BAHS p. 30 (Great Chart: 80 acres in the early 14th century, just over half by the 1340s, virtually abandoned by the 1360s-70s) | B | | |
| Pasture or ley to arable | 1-2 years | | Recalled; C | C | | |
| Fresh waste or wood to arable (assart) | 3-10 years to full yield | | C | C | x3 | |
| Open fields in 1500, 1700 | 55% of farmland (1500) falling to 25-30% (early 1700s) | | Fetched, ALLEN-M | B | | Relevant to enclosure add-on |

## 7. Grain storage

| Item | Central | Prior range | Source | Conf. | >x2? | Notes |
|---|---|---|---|---|---|---|
| Annual spoilage in granary | 8% per year | 3-20% | NOT FOUND for medieval England in what I fetched. Central chosen from the pre-modern storage-loss rates I recall (5-10% in the FAO literature for traditional stores) and consistent with the gap between sown and sold in manorial accounts | C (unsourced) | yes, free | Per-quarter loss 2%; losses are higher in a wet Q4-Q1 and for barley. Check Titow and Farmer's "decrease" entries in accounts |

## 8. Idle draught animals (the m0 term)

| Item | Central | Prior range | Source | Conf. | >x2? | Notes |
|---|---|---|---|---|---|---|
| m0 as a share of working feed requirement | 0.6 (maintenance is 60-70% of the energy of a moderately worked animal; a lightly worked horse 77%) | 0.5-0.8 | Recalled: NRC (1989) equation (work adds 25% light, 50% moderate, 100% heavy over maintenance) | B | no | The model's m0 + m1*hours is directly this: m0 = 1.0 of maintenance, m1 = extra feed per working hour |
| Tending labour per animal | 0.05-0.15 person-days per animal-day (one carter or ploughman per 2-8 animals) | 0.03-0.3 | C | C | x3 | Idle animals are still fed, so idle time does not save feed |

## 9. Second good (cloth and tools by-employment)

| Item | Central | Prior range | Source | Conf. | >x2? | Notes |
|---|---|---|---|---|---|---|
| Labour per standard broadcloth | about 100-130 person-days (spinning about 60-70, weaving 10-15, carding, fulling, finishing the rest) | 70-200 | Recalled: Carus-Wilson, Munro on the cloth industry. I did not verify. Spinning rate about 1 lb of yarn per 1-1.5 days | C | x2.5 | One weaver is supplied by 4-6 spinners |
| Wool per broadcloth | about 80 lb (about 36 kg) raw | 60-100 | Recalled: a sack of 364 lb made about 4.3 cloths (Carus-Wilson) | B- | | Equivalent to about 55 fleeces at 1.4 lb |
| Light woollen: cloth per household | about 20-40 yards per year for own use | | C | C | | |
| By-employment days per household per year | 60-90 (women's spinning and weaving, tool making) | 30-150 | NOT FOUND directly. C: Clark reports farm workers working close to 300 days in good conditions, and about 257 days for 1560-1599 (fetched, Clark ch. 12 excerpt); the slack of 60-110 days is the room for by-employment | C | yes, free | |
| Second-good labour coefficient | free (spec register #3) | | | | | Keep as free; this section gives only the order of magnitude |

## 10. Frontier and assarting

| Item | Central | Prior range | Source | Conf. | >x2? | Notes |
|---|---|---|---|---|---|---|
| Colonisable land as a share of settled land, c.1100 | 40-60% | 20-100 | NOT FOUND as a measurement. Argument: English population about 2 million (1086) to about 5-6 million (1300), land use grew less than half as fast, woodland about 15% of the land at Domesday falling to about 10% (Rackham; recalled) | C (unsourced) | yes | |
| Same, c.1250 | 15-25% | 8-40 | C | C | yes | |
| Same, c.1300 | 5-10% | 2-15 | C | C | yes | Winchester sown acreage rose 8% from 1209 to 1240 then changed little; Worcester cultivated area only 5-7% after 1150 (fetched, Campbell excerpt p. 3 n. 14) |
| Cost of clearing, person-days per acre | about 50 (light scrub 20, heavy wood 100+) | 20-150 | C: derived. Cross-check: marling cost at 8-20 shillings an acre (fetched, BAHS p. 22-23) is the closest documented reclamation cost | C | x5, free | At a day wage of 1.5-2 pence, 50 days is 6-8 shillings an acre |
| Quality of new land | Lower quality than the long-settled land (q1-q2 mainly) | | C | C | | |

## 11. Agrarian energy

| Item | Central | Prior range | Source | Conf. | >x2? | Notes |
|---|---|---|---|---|---|---|
| Energy per kg of grain | wheat 3,400 kcal/kg; barley 3,300; oats 3,850 | +/- 5% | Recalled standard food-composition values | A/B | no | Per bushel: wheat about 92,000 kcal; barley about 72,000; oats about 56,000 |
| Subsistence kcal per adult-equivalent per day | 2,300 | 1,900-2,700 | Recalled: Allen (2001) bare-bones basket about 1,940; Fogel; Dyer | B- | no (x1.4) | Per AE per year: about 840,000 kcal |
| Grain share of energy | 75-80% | 65-85 | Recalled: Dyer | B- | | |
| Grain per AE per year | 10-12 bu of mixed grains (about 1.2-1.5 quarters) | 8-14 | Derived: 840,000 x 0.78 / about 62,000 kcal per mixed bushel | B/C | no | Household of 4.75 persons (about 3.8 AE) needs about 40 bu per year |
| Feed energy for draught animals | maintenance about 15 Mcal/day (horse, 450 kg); working 20-30 Mcal/day | | Recalled: NRC 1989 | B | | Unit conversion: 1 bu of oats is about 56,000 kcal gross, so a worked horse eats about 0.4-0.5 bu oats-equivalent per day if fed only on oats |

Cross-check for H7 (not requested): with a yield of 12 bu/acre and seed of 3.5 bu, net grain is 8.5 bu per acre sown. A household of 3.8 AE needing 40 bu, plus seed already netted, needs about 4.7 sown acres, or about 7 acres of arable with a third fallow, before dues and a safety margin. The subsistence holding h* is therefore about 8-12 acres in English-type land, which is consistent with the half-virgate (15 acres) being a comfortable holding.

---

## Flags

**Items NOT FOUND (the centre is argued, tagged C):**
- Fallow N contribution (a_f); manure N per animal; leaching and erosion rates; K_N. All of these are free or near-free.
- Yield loss from missed windows (pi_w).
- Grain storage spoilage; I propose 8% per year, an argument with no medieval source.
- Sheep per acre; fodder per ox and per horse.
- Frontier stock and the clearing cost in person-days.
- By-employment days per household.
- Multi-year bad-run frequency: only the SCHN-J persistence (20-30%) is evidenced.

**Needs a verification pass (recalled, not re-checked):** King-Davenant table; Titow and Langdon work rates; Power wool weights; Carus-Wilson cloth conversions; NRC horse equation; Slicher van Bath yield ratios for N. France; Broadberry et al. arable share; Allen 2008 nitrogen terms (only the abstract was reachable, and my attempt on the Powlson 1986 abstract failed on a URL-length error); the Shiel and Campbell fertility papers (not read).

**Disagreements and inconsistencies:**
- The UCD paper gives 3.5% and 5% for a 1 degree change, and 5.4% and 10% for rainfall; I report the range.
- BRK says grain holds about 90% of N uptake; the usual figure is lower (about 75%). Not resolved.
- Team-days per acre (1.7) exceeds the recalled capacity of a team (140-200 days) at 100-150 acres per team; the model should use the lower acres-per-team and fewer passes.
- UCD's price-yield elasticity (-0.3 to -0.8) differs from the King-Davenant implied flexibility (about 3 at a 10% deficit). Both are legitimate but are not the same measure, so H8's shape check against King needs care.
- ALLEN-M's modelled yields (7.5-27.5 bu/acre) depend on the manure per acre assumed and are model outputs, not measurements.

**Spec items the evidence contradicts or strains:**
1. The spec says Q2 is sowing and Q3 is harvest. Winter wheat and rye were sown in Sep-Oct, i.e. late Q3 and Q4, and only spring corn was sown in Q2. Either add a Q4 sowing window or accept that the model has spring-sown crops only.
2. A Y_max in the spec is a single "by quality" value; the evidence has a x3 spread across quality classes (6-9 to 15-27 bu/acre) and an additional x2 between demesne and peasant.
3. The spec's N balance has manure per animal as ev. No source gives the N per animal; the inferred range is x3-5 wide, so it is effectively free. Likewise a_f, leaching, erosion and K_N. Unless a source is found, at least 5 of the soil items should be counted in the effective free total, which pushes against the ceiling of 40.
4. The spec's H8 dampened-response clause (elasticity under 1 at deficits up to 10% with high stocks) sits against the King table (price +30% at a 10% deficit). Under high stocks the clause may hold, but the table does not show it.
5. 'Fallow is one third of the arable' holds for the midlands three-field system only. E. Norfolk and Kent fallow was 8-25%, and two-field systems fallowed half.
6. French-type values: I found nothing fetched for northern France in this session. Slicher van Bath, Le Roy Ladurie and Postan comparisons are all recalled and unchecked, so the French-type column rests on one unverified source and should be filled in a second pass.
