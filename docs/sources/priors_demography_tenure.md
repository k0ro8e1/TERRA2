# Priors: demography, tenure, dues, prices, verification checks (Bundle 1a.1, assignment 4)

Conventions. Tags: A = direct measurement, B = secondary synthesis, C = inferred or unsourced. "Free?" = plausible range spans more than a factor of 2, so the model counts it as effectively free. "Page" for books in the library is the printed page; PDF pages are given where useful. No quote over 15 words. "Not seen" = I could only reach an abstract, a summary, or a secondary citation, not the table itself.

Access note. Direct downloads (curl) of Clark, MeasuringWorth, Bank of England and publisher hosts returned proxy 403. I therefore could not compute annual-series statistics (item 10) and had to rely on page-summary fetches. Items quoting a secondary fetch are marked "via".

---

## Group 1. Vital schedules (items 1, 2)

Source for the schedules: Levine, *Reproducing Families* (levine_proletarianization), "The Proletarian Population", printed pp. 104-111 (PDF pp. 120-127). Read in full. These are Levine's own stylised schedules (tier D), not measurements. Levine's inputs come from Wrigley & Schofield and family reconstitution.

| Parameter | Peasant regime (niche-limited) | Proletarian regime | Source / page | Tag | Free? | Model mapping |
|---|---|---|---|---|---|---|
| Female mean age at first marriage | 26 (16th-17th c.); deferral until a niche or dowry | 23 | Levine pp. 105, 110 | B | No (23-26) | Holder-household formation age; landless formation age. Use as the centres of two situation-driven schedules, with elasticities η_n, η_w around them. |
| Permanent celibacy | ~10% | ~5% | Levine p. 110 ("perhaps 10 to 5%") | C | Yes (5-20%) | Share of cohort that never forms a household. Peasant value is soft, see flags. |
| Natural fertility, years at risk | to ~40, about 14 years at risk from 26 | 17 years at risk (23-40) | Levine pp. 106, 110 | B | No | Fertility window. |
| Marital live births by period | 2.25 (ages 26-30), 1.50 (31-35), 1.00 (36-39) = 4.75 | 2.50, 1.60, 1.40, 0.40 (final 2 yr) = 5.90 | Levine pp. 106, 110 | B | No | Age-specific marital fertility (per woman per 5 yr). Proletarian is about +10% on peasant at like ages. |
| Loss of fertility to marriage break by death | about 1/6 of births | about 1/6 (4.92 = 5.90 × 5/6) | Levine pp. 108, 110 | B | No | Handled by explicit adult mortality in 1a-HH. |
| Illegitimacy share of births | ~2% | ~4% | Levine pp. 108, 110 | B | Yes (1-6%) | Births to non-married women: join landless pool. |
| Infant mortality | about 1 in 6 | similar; 65% survive to 23 | Levine p. 108 | B | No | Infant hazard. |
| Survival to mid-twenties | about 2/3 | 65% to age 23 | Levine pp. 108, 111 | B | No | Child/youth survival. |
| Life expectation at 25 (both sexes) | about 30 yr | "little different" | Levine p. 108; life expectation near age 30s about 25 yr (p. 105) | B | No | Adult hazard calibration. |
| Share of marrying survivors | 90% | 95% | Levine pp. 108, 111 | C | Yes | Ties to celibacy row. |
| Replacement rate (per generation) | 1.15 (+15%) | 1.58 (+58%) | Levine pp. 108, 111 | B (see flag) | No | Output check: peasant regime should be near-stationary. |
| Generation length | 35 yr | 32 yr | Levine pp. 108, 111 | B | No | Check only. |
| Peasant-regime doubling time | about 185 yr (five generations, "not quite doubled") | n/a | Levine p. 108 | B | n/a | Sanity check on H1-H5 population paths. |
| Only 3 of 5 families survived by a male heir | yes | - | Levine p. 105, citing Wrigley | B | No | P(no male heir) about 0.4 per household per generation; feeds partible/impartible rules and "surplus children". |

Independent anchors for the same quantities.

| Quantity | Value | Source | Tag | Note |
|---|---|---|---|---|
| Female mean age at first marriage, England 1550 onward | above 24 throughout, except a few decades in early 1800s | Cambridge Group blog "What age did people marry" (2024), via fetch | B | Chart values not readable. |
| Female age at first marriage, Lincolnshire reconstitutions | 21.4 before 1348, 24.6 after | Cardiff ORCA 103621 (paperEHR), citing Hallam; via fetch; Not seen (table) | B | Pre-plague marriage was earlier than Levine's 26. |
| Female age at marriage, model steady states | about 18 under high mortality (c.1300-1420), 24.1 after c.1421 | same paper | C | Model output, not measurement. |
| Never-married share, that paper's model | 0.155 (high mortality), 0.147 (low); sample mean 0.128, SD 0.031 | same | C | Suggests peasant celibacy 12-16%, above Levine's 10%. |
| National e0, England | 34.6 (1500s), 36.9 (1550-1649), 33.8 (1600-1699), 35.9 (1650-1749) | Oxford Nuffield DP 83 (djp83.pdf), Table 1 p. 24, listing Wrigley-Schofield national e0; via fetch | B | Gives e0 about 34-37 in the peasant regime. |
| e0 high-mortality medieval regime | about 23 (Canterbury priory, Hatcher) vs 38 low-mortality | Cardiff ORCA 103621; via fetch | B | Medieval-to-early-modern spread is large. |
| Wrigley & Schofield tables themselves | NOT SEEN | - | - | W&S 1981 (age-specific rates, GRR, cohort celibacy) were not reachable. Do a second pass if the model needs cohort celibacy beyond Levine. |

Service in husbandry (1a-HH).

| Parameter | Value | Source | Tag | Free? | Mapping |
|---|---|---|---|---|---|
| Share of 15-24-year-olds in service, 16th-17th c. | about 60% | Cambridge Group blog "Service: not like Downton Abbey" (2025), via fetch; underlying Kussmaul 1981 (not seen) | B | Yes (40-70%) | s_sv centre 0.6 for England-type youth. Spec has s_sv as fr; this is a usable ev prior. |
| Age 15-24 share of population | at most about 19% | Kussmaul 1981, "Incidence and understanding" chapter summary (Cambridge Core), via fetch | B | No | Derived: servants about 0.6 × 0.19 = about 11% of population (my arithmetic, tag C). |
| Listings undercount the share ever in service | yes; listings (55 parish censuses 1599-1831) understate it | same summary | B | n/a | Treat 0.6 as a stock share, not a lifetime incidence. |
| Years spent in service | "up to a dozen" for labouring youth | Levine p. 92 | B | Yes (4-12) | Duration of the service stage before marriage. |
| Age at entry to service | NOT FOUND for England (Kussmaul pp. 70-80 not reachable). Spec says about 14. | Dutch analogue 13-15 (Collenteur & Paping via rug.nl paper); Kussmaul p. 71-77 unseen | C | Mild (12-16) | Keep 14; range 12-16. |
| Hiring | annual contracts (hiring fairs, Michaelmas); dismissals respond to grain prices | Levine p. 56 (English farmers expelled servants in dear years), spec §1.3 | B | n/a | Matches η_d design. |

Household size (item 2) is under VERIFY below (Group 11).

---

## Group 2. Plague (item 3)

Hazard of epidemic years.

| Quantity | Value | Source | Tag | Free? | Mapping |
|---|---|---|---|---|---|
| Plague years in England 1351-1485 | at least 30 (about 0.22 per yr, 22 per century); 19 of them national in extent (0.14 per yr) | eh.net "Economic Impact of the Black Death" (30 years); FTC WP 80 "English Economy Following the Black Death", p. 17 fn 17 and p. 40 (19 national, listing 1361-62, 1369, 1375; regional 1389, 1406, 1440), via fetch | B | Yes | Regime A (post-1348, to c.1485): p(epidemic year) about 0.2 (national 0.14, any-region 0.22). Author of FTC WP 80 not verified. |
| Typical local return interval, later 14th c. | about 10 years | eh.net (Europe, per locale) | B | Yes | Same regime, per-community hazard about 0.1 per yr. |
| Epidemics later, rural England 1538-1837 | most of 404 villages had at least 1 year with burials 4× normal; rarely twice | Levine p. 107 (summarising parish-register surveys) | B | Yes | Regime B (post-1485, village level): hazard of a "4× year" about 1/300 to 1/150 per yr. |
| Years above 2× normal burials in a village | Bottesford (pop. about 600): 12 in 160 yr before 1740 (7.5 per century) | Levine p. 107 | B | Yes | Regime B moderate-crisis hazard about 0.075 per yr per village. |
| Pre-1348 | no plague; famine 1315-19 killed about 15% (FTC WP 80 p. 15) | FTC WP 80 | B | n/a | Famine route is separate (harvest shortfall, spec §1.3). |

Severity.

| Event type | Mortality (share of population) | Source | Tag | Free? |
|---|---|---|---|---|
| Black Death 1348-51, England national | about 46% fall (4.81M in 1348 to 2.60M in 1351) | Broadberry et al., English medieval population series (Warwick Venice3 paper english_medieval_population.pdf), via fetch | B | Yes: 40-50% |
| Black Death, other readings | England 40%+ (Hatcher 1994, cited there); 25% (Russell, Miskimin); 40% (Postan, FTC WP 80 p. 6); some localities up to 65% (p. 19); Europe about one half "defensible" (eh.net); Benedictow first-edition Europe-wide 60%, later called cautious (Cambridge Core chapter blurb) | as listed | B | Yes |
| 1361-62 (second plague) | 10-20%, heavy on children | eh.net | B | Yes |
| 1369 | 10-15% | eh.net | B | Yes |
| Later 14th-15th c. | as low as 5%, rarely above 10%, more localised | eh.net; FTC WP 80 p. 16 | B | Yes |
| Single village, 1610 plague (Bottesford) | about 1 in 6 | Levine p. 107 | B | n/a |
| Population level after, 1377 / 1400 / 1450 | 2.50M / 2.08M / 1.90M (-48% by 1377 vs 1348 peak) | Broadberry et al. (Warwick paper), via fetch | B | n/a |

Recommended draw (no calendar timing), tag C for the combination.
- Pandemic shock (once-per-run-scale): p about 0.003-0.01 per yr, mortality uniform 0.35-0.55.
- Recurrence regime: p about 0.15-0.22 per yr per region at first, falling with time since the pandemic; mortality lognormal with median 0.08, 90% interval 0.03-0.20 (children-weighted).
- Quiet regime: p about 0.075 per yr for a 2× burial year, with mortality 0.02-0.17.

---

## Group 3. Tenure and holdings (items 5, 6, 7)

### 5. Chippenham (VERIFY)

Verified in the Brenner 1982 reply (brenner_debate), printed p. 305 (PDF 315) with footnote to Spufford, *Contrasting Communities* (1974), ch. 3. The brief said pp. 305-306. The Chippenham passage is on p. 305 only. It is also mentioned at p. 153 and in the notes at p. 155 n. 59.

| Claim | Verified value | Page | Tag | Comment |
|---|---|---|---|---|
| Half-virgate size, 13th c. | 15 acres, "predominant" | Brenner p. 305 | B | Confirmed. Compare Howell (Leics.): half-yardland about 12 acres (Brenner p. 153; PDF 163). So the half-yardland is 12-15 acres. |
| Share of holdings over 30 acres, second third of 15th c. | still only a fifth | p. 305 | B | |
| Holdings 27 acres or more, 1540 | 22 of 42 | p. 305 | B | Confirmed. |
| Holdings 50 acres or more, 1540 | 12 (including demesne), holding 1,560 acres of 2,265 cultivated; demesne 780 acres | p. 305 | B | Confirmed text. |
| Concentration share quoted | text says 64% | p. 305 | B | Arithmetic gives 1,560/2,265 = 69%. See flags. |
| 1544 | only six half-virgate holdings; 11 tenants (18%) with over 50 acres had 60% of land | pp. 153, 165 area | B | Different year and count basis (about 61 tenants vs 42 holdings). |
| 1636 | no half-virgates; 69% of land in holdings over 90 acres | p. 153 | B | |

Mapping. Chippenham is the target size trajectory for English-type engrossment (half-virgate 12-15 ac, to many holdings 27-50+ ac after about 270 yr). It is a pattern check for H-class outcomes, not a parameter. One village, one source (Spufford's tables not seen).

### 6. Distribution around 1279-1300

Kosminsky (1956, pp. 92-5, 203-4, cited by Brenner p. 247 n. 45) was not directly readable. The best accessible numbers are Kanzaka's Hundred Rolls analysis (EHR 55:4, 2002; Cambs, Hunts, Oxon, Warks) as tabulated in Bekar & Reed, "Land Markets and Inequality: Evidence from Medieval England" (June 2012 draft; Lewis & Clark), and Campbell, "The Agrarian Problem in the Early Fourteenth Century", Past & Present 188 (2005). Both via fetch, tables not seen directly.

| Class (acres) | Villein (unfree) tenants, 1279-80 | Free tenants, 1279-80 (excl. landless) | Free incl. 20-40% landless | Tag |
|---|---|---|---|---|
| Large: virgate (30 ac) or more | 22% | 18% | 11-15% | B |
| Middle: 15-30 (half to one virgate) | 31% | 12% | 7-9% | B |
| Small: under 15 (less than half-virgate; cottar/smallholder) | 47% | 70% | 76-82% | B |

Plot or holding size among free tenants (acres): 0-1: 46-66%; 1-6: 13-21%; 6-10: 3-6%; 10-15: 2-3%; 15-20: 4-7%; 20-30: 1-2%; 30-40: 4-7%; 40+: 5-8% (Bekar & Reed, from Kanzaka). Campbell 2005: 59% of free holdings under 6 acres vs 36% of villein holdings (p. 34); about 250,000 freeholders (two-thirds) under 10 acres, half of those one acre or less (p. 23); possibly a third of non-seigniorial rural households held at least half a yardland (p. 13). Razi (Halesowen, 1270-1320, via Bekar & Reed): 30% of 174 landholding families lost all land; 65% of poor, 10% of middling, 0% of wealthy.

| Parameter | Central | Range | Tag | Free? | Mapping |
|---|---|---|---|---|---|
| Villein holding classes at t = 0 (England) | 22 / 31 / 47% (virgate+, half to 1 virgate, under half) | each ±8 points | B | No | Initial holder-size draw for villein plots. |
| Free holding classes | 18 / 12 / 70% | each ±10 points | B | No | Same for free plots. |
| Share of households landless at t = 0 | 20-30% (Bekar & Reed test 20-40%) | 10-40% | C | Yes | Landless pool. Not directly measured here. |
| Holdings per household | NOT FOUND. Propose 3 plots/household (6,000 plots over 2,000 hh), mean about 10-12 ac arable | 1-8 | C | Yes | A model plot is a bundle of strips. Typical medieval parcels were quarter-acre to acre fragments (Bekar & Reed trade in ¼-acre units, citing Campbell 2006), so 6,000 plots is coarse: 4-5 acres each if mean holding is 12 ac. |
| Subsistence minimum | 18 acres arable (Kitsikopoulos, cited in Campbell p. 13 n. 34); Titow's minimum doubled if rent takes 50% (Brenner n. 93, PDF 276) | 10-24 | B | Yes | Viability line for niche households. |

Kosminsky-specific shares of virgaters / half-virgaters / cottars separately: NOT FOUND in accessible text. The three classes above are Kanzaka's thresholds (30 / 15 / below), which map to virgater / half-virgater / smallholder-cottar.

### 7. Tenure corners and inheritance

| Quantity | England c.1279-1300 | Northern France (13th c.) | Source | Tag | Free? | Mapping |
|---|---|---|---|---|---|---|
| Demesne share of cultivated land | about one third (1279); "one-third as against one-eighth to one-tenth" in France | 10% or less (Normandy, Bois), 10-12% (Paris region, Fourquin); 12% Ile-de-France later 15th c. (Jacquart) | Brenner 1982 pp. 243, 247, 294 (n. 158) | B | No | Demesne share: England 0.33, France 0.10. |
| Villein (customary, unfree) land | about one third (a "good third" in 1279) | n/a (cens) | Brenner pp. 247, 294 (Kosminsky 1956, pp. 92-5, 203-4) | B | No | 0.33. |
| Free land | about one third | cens covers 85-90% (five-sixths to nine-tenths) | Brenner pp. 247, 294 | B | No | England free 0.33; France cens 0.85-0.90 (fixed, hereditary). |
| Campbell cross-check | free:villein 60:40 on lay manors 1300-49 (70:30 small, 55:45 large); national tenanted land about 48-50% free, 50-52% villein; tenanted land more than twice demesne | - | Campbell 2005 Table 4 p. 27, pp. 20, 36 (via fetch) | B | No | Consistent with Brenner's thirds: tenanted two thirds split about equally. |
| Fixity of French dues | cens, tallage and entry fines fixed and hereditary by 1250-1300 | yes | Brenner p. 243 | B | No | Fixity corner: France fixed; English villein land arbitrary. |

Inheritance prevalence. Evidence is early modern and local; no regional medieval proportions were found.

| Place / period | Share partitioned among sons | Source | Tag |
|---|---|---|---|
| Kent (gavelkind default; all Kent), Somerden hundred 1550-1700 | 45% of testators with more than one son divided among sons; 35% one son; 22% of sale conveyances concerned shares | Kent Arch. Soc. journal 142, "Gavelkind on the Ground" (via fetch) | B |
| Odiham, Hampshire | 34% divided; 45% eldest son | same article, citing Stapleton | B |
| Cambridgeshire to Lincolnshire | 32-57% divided | same, citing Erickson | B |
| Kibworth Harcourt, Leics. | under 10% left land jointly | same, citing Howell | B |
| Midlands in general | impartible/ultimogeniture are the norm (Borough English in parts of England); unsourced as a regional map | Britannica fetch (no regions named) | C |
| Northern France | NOT FOUND in this pass | - | - |

Proposal (tag C): partible share by corner: Kent-type 0.45-0.6; East Anglia/fen-type 0.3-0.5; Midland-type under 0.1-0.2; French cens corner: not sourced, leave free (0.2-0.7) until a second pass. Mapping: prior over per-corner P(partition) plus the 40% no-male-heir share.

---

## Group 4. Dues, fines, arrears (item 8)

| Parameter | Value | Source | Tag | Free? | Mapping |
|---|---|---|---|---|---|
| Lords' take from villein holdings, England | about 50% of tenants' total produce (Postan estimate) | Brenner p. 247 (citing Postan) | B (contested) | Yes | Upper bound. |
| Lords' take, northern France | 9-10% of customary peasants' output (Bois) | Brenner p. 247 (Bois, *Crise du féodalisme*, p. 191) | B | Yes | Cens corner. Excludes tithe, tax, banalités. |
| Counter-evidence for England | lords took 18-23% of net land revenues c.1300; seigniorial income 14-20% of rural income; the 50% claim is disputed | Campbell 2005 pp. 5, 15, 17 (via fetch) | B | Yes | Lower bound for English villein dues as share of output: 0.2-0.3. |
| Villein vs free rent per acre | villein 6.8-7.1d; free 3.5-4.1d (free tenants paid under half the market rent) | Campbell 2005 pp. 22-23 | B | No | Villein rent/acre about 1.8-2× free. |
| Villein rents and services as share of manorial rent income | 57% all lay manors; 45% small; 62% large | Campbell Table 4 p. 27; Munro lecture notes | B | No | Villein share of lords' tenant income. |
| Labour services | about a fifth of rents on lay manors nationally; 25-33% of villein rents | Campbell pp. 36-37; services 12% of seigniorial income all manors (Munro 06manorial) | B | Yes | Dues mix per corner: England villein: money 0.67-0.75, labour 0.25-0.33. French cens: labour about 0 (Brenner p. 244: services "inconsequential"). |
| Entry fines | about 3× annual rent usual (Dyer); Halesowen abbot doubled fines for inheriting sons; 1688 advice: a 21-year lease with a fine of about one year's value | Campbell p. 41 (via fetch); Brenner debate (Cooper), n. on Delamer, PDF 189 | B | Yes (1-3×) | Fine at succession: arbitrary corner, centre 1-3× annual rent; fixed corner: fixed nominal, about 0.5-1× rent. |
| Entry fines "at will" vs fixed | arbitrary fines mainly West, northern borders, and (with heritable tenure) East Anglia, midland plain, fens, South Downs, south coast; heritable+fixed gave quasi-freehold | Brenner pp. 294-295 (Kerridge 1969, pp. 38-9) | B | n/a | Share of English customary land with arbitrary fines: plurality, no number found. |
| Arrears and eviction | usual punishment for a villein who defaulted was a fine; few evictions outside Cistercian clearances; lords reluctant to evict for arrears | Postan & Hatcher in Brenner debate, p. 76; Campbell p. 43 | B | n/a | P(eviction | arrears) low in medieval corner. |
| How much arrears before eviction/surrender | NOT FOUND (medieval). 17th c.: arrears under 1 year can be "set right" by the fine | Delamer 1688, PDF 189 | C | n/a | Arrears tolerance threshold about 1 year of dues (C). |
| Arrears level | 1693: about 12% of total rent receipts (Habakkuk, Brenner-debate n., PDF 189); extreme 1735: £9,339 arrears vs £2,089 collected on a £6,800 rental | same | B (17th-18th c.) | Yes | Modern bound, not medieval. |
| Default / write-off rates, medieval | NOT FOUND | - | - | - | Propose normal-year arrears 3-10% of dues, write-off under 2%, severe-year arrears up to 30% (C). Civil-war arrears were written off in England; Beauvaisis systematic (Goubert pp. 526, 529-30) (Brenner debate, Cooper n. 125). |

Recommended prior for the dues share of villein holding output (C-synthesis of the above): English villein corner central 0.30, range 0.15-0.50; French cens corner central 0.10 (0.05-0.15). Both ranges are wider than 2×, so they are free parameters; the English/French contrast itself (about 3-5×) is the thing the model should reproduce.

---

## Group 5. Lease terms (item 9)

| Setting | Terms | Source | Tag |
|---|---|---|---|
| England, ecclesiastical demesnes | Westminster Abbey: 12 yr c.1400 to 30-40 yr c.1450; Canterbury: 5-10 yr before 1500, 15 yr, then 30-40 yr by the 1520s; Worcester bishops: 40+ yr by mid-15th c.; terms of 40+ yr common on monastic estates by 1500; 15 of 18 monastic leases on Seymour lands before 1533 ran 30-70 yr, 3 for lives | Cooper in Brenner debate, p. 162 (PDF 172), with nn. 82-85 | B |
| England, west country | leases for lives; three lives determinable on years from early 16th c. | same p. 162 | B |
| England, lay estates early 16th c. | most 21 yr or longer; 21 yr and three lives dominant 16th-17th c.; 13 Seymour leases 1514-35: 8 of 21-36 yr, 5 for 3-4 lives; Percy, Shrewsbury, Rutland (from 1540), Oxford (1550s) at 20-21 yr | same pp. 162-163 and nn. | B |
| England, 1550-1700 | prevalent: 21 yr and three lives, often determinable on 99 yr | Cooper, PDF 182 | B |
| England, demesne leasing timing | most demesnes leased by 1400, all by 1450 (Du Boulay) | Munro WP39 (via fetch) | B |
| England, copyhold "lives" | counted as about 7 yr each (three lives about 21 yr) | Munro 07agrmd1 (Campbell), via fetch | C |
| France, later 15th-16th c. | great majority 6-9 yr; 9 yr common in Picardy and Normandy; longer in Soissonnais and Beauvaisis; 6-9 in Languedoc; some Paris-region leases for three lives or up to 99 yr; metayage and fermage leases mostly 5-9 yr | Cooper p. 164 (PDF 174); Croot & Parker p. 84 (PDF 94) | B |

Proposed model prior (C, built from the above): England 15th-16th c.: mean lease length 21-30 yr; mixture about 15% at 8-12 yr, 50% at 21 yr (or 3 lives), 25% at 30-50 yr, 10% at 60-99 yr. France: mean about 8-9 yr; about 85% at 6-9 yr, 15% longer. Spans more than 2× between regions (free), but lease-length is not itself a spec parameter beyond "lease remaining."

---

## Group 6. Prices, inflation, wages and rents (items 4, 10, 11)

### 4. King / Davenant (VERIFY): verified

Table (Davenant's rule, attributed to Gregory King). Source: Charles Davenant, *Essay on the Probable Methods of Making a People Gainers in the Balance of Trade* (1699), in Whitworth (ed.), *Political and Commercial Works*, 1771, vol. II, pp. 224-5. Read via McMaster HET archive text and hetwebsite.net "King-Davenant Law". Price rise is above the common (normal-harvest) rate.

| Harvest shortfall d | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 |
|---|---|---|---|---|---|
| Price rise p (fraction of normal price) | 0.3 | 0.8 | 1.6 | 2.8 | 4.5 |
| Price multiple 1 + p | 1.3 | 1.8 | 2.6 | 3.8 | 5.5 |

Notes. HET says King's original source has never been found. The McMaster text renders the third entry as "1.6" against "3 tenths" and ".8" in tenths; read as 3/10, 8/10, 16/10, 28/10, 45/10. Tag B (17th-century political arithmetic, not a measured medieval response). My fit, tag C: 1 + p ≈ exp(3.1·d) within about 15% (d = 0.1-0.4) and under-predicts at d = 0.5 (4.7 vs 5.5). Implied short-run elasticity near -0.33 at small shortfalls, steeper beyond. Mapping: price response of market-sold grain to a harvest shortfall; use as a convex prior for the price-harvest link, with the medieval response probably weaker because markets were thinner (untested).

### 10. Long-run price drift (inflation prior)

I could not download the annual series (Clark; Bank of England millennium dataset; MeasuringWorth host blocked). The numbers below are compound rates calculated by the fetch tool from MeasuringWorth's decadal "cost of living" table (Table 17, Clark's English series, 2010 = 100), so they are approximations (tag B-).

| Period | Drift (% per year) | Index endpoints |
|---|---|---|
| 13th c. (1200-1300) | +0.5 | 0.091 to 0.152 |
| 14th c. | +0.1 | 0.152 to 0.169 |
| 15th c. | about 0 | 0.169 to 0.166 |
| 16th c. (1500-1600) | +1.3 | 0.166 to 0.59 |
| 1540-1600 | +1.5 | 0.234 to 0.59 |
| 17th c. | +0.3 | 0.59 to 0.80 |
| 18th c. | +0.7 | 0.80 to 1.57 |

Volatility. Decade-to-decade moves before 1500 were mostly within about ±5-25%; largest pre-1800 jump was +50% over 1540-50 (MeasuringWorth fetch). Annual mean and variance by regime: NOT FOUND (series not obtainable here).

| Parameter | Central | Range | Tag | Free? | Mapping |
|---|---|---|---|---|---|
| Quiet-regime drift μ (outside the 13th and 16th c. inflations) | +0.2%/yr | -0.3% to +0.7% | B- | Yes (sign not fixed) | Baseline π_t drift draw; 14th-15th c. were flat. |
| 13th c. inflation regime drift | +0.5%/yr | +0.3 to +1.0 | B- | Yes | Mild-inflation regime. |
| 16th c. inflation regime drift | +1.4%/yr | +1.0 to +2.0 | B- | Yes | Strong-inflation regime. |
| Annual SD of total price-level change | about 10-15% | 6-20% | C | Yes | Argument: pre-1500 prices were grain-weighted and harvest-driven; Davenant's rule gives +30% for a 10% shortfall; decade-level moves of ±5-25% imply large annual swings. |
| SD of the smoothed (trend) component, to use in π_t | 0.5%/yr | 0.3-1.0 | C | Yes | Put harvest noise in W_t and the price-harvest link, not in π_t, to avoid double counting. Clark's series could set this if a later pass can reach the data. |
| Regime persistence | decades (20-60 yr per regime) | - | C | Yes | Draw regime by Markov switch, not calendar. |

### 11. Wages vs rents (VERIFY Levine p. 90): partly verified, rents not supported

Levine p. 90 (PDF 106), verified text: from about 1540 to 1770 wages rose three and a half times and rental values 20-fold. The note (n. 11, PDF 137) cites Thorold Rogers, *Six Centuries of Work and Wages*, vol. 2, p. 479, quoted in Brailsford, *The Levellers and the English Revolution* (1976), p. 451. So it is a quote of a 19th-century author via a secondary source, not a series.

| Series | 1540(s) | 1770(s) | Multiple | Source | Tag |
|---|---|---|---|---|---|
| Money earnings (annual, £) | 4.68 | 16.35 | ×3.5 | MeasuringWorth earnings study 2017 (Clark series), via fetch | B |
| Farm wage (d/day) | 4.4 (1540-59) | 13.4 (1770-79) | ×3.0 | Clark, "Land rental values and the agrarian economy: England and Wales, 1500-1914", EREH 6(3), 2002, pp. 281-308, Table 7 (via scispace fetch) | B |
| Nominal rent per acre (£) | 0.077 (1540-59) | 0.648 (1770-74) to 0.722 (1775-79) | ×8.4 to ×9.4 | Clark 2002, Table 8 | B |
| Same, from 1500-39 base | 0.044 (very few observations) | same | ×15-16 | Clark 2002, Table 8 | C |
| Price index (1860-69 = 100) | 24.7 | 67.2 | ×2.7 | Clark 2002, Table 7 | B |
| Cost of living (2010 = 100) | 0.234 | 0.98 (1770) | ×4.2 | MeasuringWorth Table 17 | B |
| Real rent index (incl. taxes) | 18.1 | 62.1 | ×3.4 | Clark 2002, Table 7 | B |

Result. Levine's wages ×3.5 is confirmed (MeasuringWorth ×3.49; Clark farm wage ×3.0). His rents ×20 is not: Clark's per-acre rent rose about 8-9 times from the 1540s, and about 15-16 times only from the weak 1500-39 base. So rents rose about 3× faster than wages, not 5.7×. Mapping for H11: rent/wage ratio rising 2.5-6× over about 230 years (central 3×). Spans a factor of 2.4, so it is borderline free.

---

## Group 7. Court access (item 12)

No success rates were found. Qualitative evidence only.

| Point | Evidence | Source | Tag |
|---|---|---|---|
| Villeins lacked access to the king's common-law courts for their holdings; the lords' courts were the forum | villeins excluded from the king's courts; their land was legally the lord's | Brenner pp. 249-250 (PDF 259), 261 (PDF 271), 294 (PDF 304); Cambridge Group blog "Law in medieval England" (2025) | B |
| In practice, custom was enforced inside manor courts and village juries, and protected villeins | villein tenure often gave security and hereditary interest; villein rents tied to community custom, lower than market | Postan & Hatcher p. 76; Kanzaka 2002 abstract (EHR 55:4) | B |
| Default punished mainly by fines, not eviction | "remarkably few" arbitrary dispossessions | Postan & Hatcher p. 76 | B |
| Royal-court recognition of copyholders begins early 16th c. | Kerridge and Gray both agree copyholders could get recognition from the early 1500s | Brenner p. 295 | B |
| Protection against high fines came late | courts began to treat "unreasonable" fines as void only by the early 17th c.; before that, no legal limit that held on appeal | Brenner p. 296; Croot & Parker pp. 81-82 (nn. citing Simpson 1964, p. 161; Tawney 1967) | B |
| Survivors were richer tenants | holders who survived arbitrary fines were often substantial | Brenner p. 296 | C |
| Success rates | NOT FOUND (no counts; Briggs & Schofield 2020 and Poos & Bonfield 1998 flagged as sources, not reached) | CamPop blog | - |

Proposal (tag C) for c_court (probability a customary-tenant contest succeeds, scaled by S_v): central 0.25, range 0.05-0.6. Argument: success mainly through collective custom; individual suits against a lord in his own court were rare and rarely won; the royal route was closed to villeins until the 16th c. Free tenants would use royal courts with high success. Free (more than 2×).

---

## Group 8. VERIFY summary (Laslett, plus others)

### 2. Laslett mean household size

| Claim | Result |
|---|---|
| Mean household size 4.75 | PARTLY VERIFIED. Laslett's 1969 *Population Studies* abstract states mean household size was "relatively constant at 4.75 or a little below" from the 16th century to 1911 (England and Wales; 100 English communities analysed). A secondary article (core.ac.uk 8766869, n. 2) quotes Laslett's national figure as "4.75 or less" from end-16th to early-20th c. Chapter: Laslett, "Mean household size in England since the sixteenth century", in Laslett & Wall (eds.), *Household and Family in Past Time* (1972), ch. 4, pp. 125-158. The exact page of the 4.75 table was not confirmed. |
| Period 1574-1821 | Not confirmed in the accessible text. |
| Sample means from other studies | Laslett's 91 non-metropolitan (provincial) parishes: 4.7; London sample: 5.75 (core.ac.uk 72943 Table 1 p. 4; SAS OxfDaySchool, 1695). |
| Range across communities | NOT FOUND. Proposed C range 3.5-6.5 across communities (sampling spread plus servants). |
| Variation by status | Mean size rose with social rank, mainly through servants rather than kin (1969 abstract). |
| Model check | 9,500 persons / 2,000 households = 4.75, matching. Under a stricter reading (4.7), N changes about 1%. |

Rate it B for the mean (4.7-4.75), C for the range.

---

## Flags

Not found.
- Annual mean and variance of the price-level change by regime (item 10): data hosts blocked; centre and SD proposed as C.
- Kosminsky's own virgater / half-virgater / cottar split (item 6); used Kanzaka via Bekar & Reed instead.
- Initial holdings per household and plot-size distribution at plot level (item 6); proposal C.
- Laslett's range across communities (item 2); proposal C.
- Default or write-off rates and the arrears threshold before eviction in the 13th-15th c. (item 8).
- Court success rates (item 12).
- Northern France inheritance prevalence (item 7).
- Kussmaul entry age; only the 60% share was found.
- Wrigley & Schofield tables (celibacy by cohort; age-specific rates); only Levine's schedules plus a few secondary anchors.

Disagreements between sources.
- Levine's rents ×20 (p. 90) vs Clark (about ×8-9 per acre, 1540s to 1770s). Wages ×3.5 holds. Recommend not using ×20.
- Postan's 50% of villein output vs Campbell's 18-23% of net land revenue to lords (and Bois's 9-10% for France). The English figure should be a wide prior (0.15-0.50).
- Chippenham concentration: Brenner p. 305 says 64% of land in the 12 holdings of 50+ acres, but 1,560/2,265 = 69%; elsewhere (pp. 153, 165 area) 60% for 1544 and 11 tenants (18% of the total, implying about 61 tenants) vs 42 holdings in 1540. Count basis differs. Treat as "about 60-69%".
- Half-virgate: Chippenham 15 acres; Leicestershire half-yardland about 12 acres (Howell); Kanzaka thresholds treat a virgate as 30 acres. So half-virgate is 12-15 acres.
- Celibacy: Levine says about 10% for peasants; Lincolnshire-based model values are 13-16% (Cardiff paper), and my recollection of W&S cohort celibacy in the 17th c. is higher still (not verified). Keep range 5-20%.
- Levine arithmetic. p. 108: 4.75 total fertility reduced by one-sixth is 3.96, not 3.75 as printed. The downstream numbers (3.82, 2.56, 2.30, replacement 1.15) inherit the slip; with the correct figure replacement is about 1.2 (+20% per generation, not +15%). The proletarian line (5.90 × 5/6 = 4.92) is arithmetically correct. This matters because the peasant regime should be near-stationary.
- Plague: Levine (p. 107) says plague and epidemic mortality are overrated in long-run population terms; Broadberry et al. show a 46% fall in 1348-51 and no recovery for a century. Not contradictory (different periods), but regime-dependent: the 1a model needs a time-since-pandemic hazard, not one flat rate.
- The spec's "youth enter service at about 14 (ev)" is unsourced here (C); the service share 0.6 is sourced (B).
- Brief said Brenner "pp. 305-306" for Chippenham; the passage is p. 305 only.

Items for memory (from this session). None of the user's personal details came up; no memory use was needed.
