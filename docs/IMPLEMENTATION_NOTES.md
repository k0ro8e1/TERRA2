# Implementation notes (Stage 1a)

Choices made while coding that the spec v1.2 leaves open. None changes a pattern definition or a user
decision; each is a reading of the spec. Decisions that do go beyond the spec are logged in
`docs/DECISIONS.md`, each with a `pre-decision/...` branch.

## Bundle 1a.2: physical world and demography

- **Calendar.** The year runs Q4 (winter sowing) → Q1 (slack) → Q2 (spring sowing, fallow ploughing) →
  Q3 (harvest), then the Michaelmas annual step. Peak sub-windows are about 15 working days; a slack quarter
  has 65.
- **Field labour.** Explicit tasks (plough, sow, reap, thresh) plus the rest of the per-acre total
  (`total_days_acre`, SRC-A §1, 25-30 person-days) spread over the three peak quarters, plus ox tending.
  With the explicit tasks alone (≈ 5 days an acre) no holding ever needed hired labour.
- **Oxen** limit ploughing only; other work needs hands only. Fallow ploughing and tending are done when
  labour allows and do not enter the missed share.
- **Labour demand** (§1.10): a vacancy is posted only while the expected marginal yield of a day of crop
  work, π_w × expected crop / task days, covers the wage, and only up to grain left after food until the
  harvest. Without this, wage bills ate households' food and herds.
- **Labour supply** (§1.10): households supply surplus days only if their reservation wage, the average
  product of a day on their own plot × (1 + r_risk), is at or below the posted wage. The landless and
  hungry households have a zero reservation wage. The peak wage is floored at the supply-weighted mean
  reservation wage.
- **Harvest wages** are paid out of the crop after the harvest, capped at the employer's grain; workers
  share what was paid.
- **Goods market** is a posted-price barter of grain for cloth; budgets balance by construction. Real
  prices are renormalised so that the Laspeyres index is 1; nominal = real × P_t.
- **Culling** is annual (B6h): a hungry household culls a share of its herd proportional to its
  shortfall, sheep at full rate, oxen at half.
- **Demography (core).**
  - No ages. Adults die at one of two hazards. The fecund-age hazard is set so that `marriage_broken` (one
    in three, Levine p. 108) of marriages end by death before fecundity ends. The older hazard is set so
    that life expectancy at 25 equals e25.
  - Candidates (adult unmarried children) face competing hazards: niche (holders only), wage, celibacy.
    Expected age at marriage = entry age + 1 / total hazard, so niche scarcity delays marriage and cuts
    fecund years (Levine's mechanism).
  - Widows and widowers of fecund age remarry a candidate at the base marriage hazard.
  - A forming couple that finds no vacant plot may receive one plot from its parents if they keep
    ≥ h*_min × h* (subdivision). The probability is the partible-inheritance custom.
  - The dowry covers the couple's basket reserve plus seed for a typical holding.
- **Plague.** No plague before the first pandemic (SRC-D §2). After a pandemic, a recurrence regime decays
  linearly to the quiet regime over `plague_quiet_after` years.
- **Burn-in.** 50 years under arm-(0) rules, plague off, before t = 0. Spec §1.1 prescribes this for
  1a-HH; it is applied to the core as well, because the t = 0 draw has more children than the regime
  sustains. Without it the first century shows a composition crash.
- **S_v** decays toward its initial value S_v(0), not to zero (applies from 1a.3).
- **m1** is a check value implied by m0 (m1 = (1 − m0)/m0), not a separate ev.

## Bundles 1a.3-1a.5: lords, tenure, leases, observation

- **Field work** is split three ways:
  - Core operations (plough, sow, reap): undone work loses that area's crop; late work loses π_w.
  - The rest of the per-acre work: undone loses π_w; a quarter of it is done in the slack season.
  - Other work (fallow ploughing, ox tending): does not enter the yield.
  Labour goes to core work first.
- **Labour demand.** A core day's marginal value is the crop it saves; a rest day's is π_w of that.
- **Pooled plough teams.** Unused ox-days pass to households on the same estate (SRC-A §5).
- **Seed corn** is protected from consumption between the harvest and the Q4 sowing.
- **Herds** move toward their target at the growth rate, halved under hunger (breeding and implicit
  purchase). Grain-fodder shortfalls kill only the horse share. Oxen are culled only under severe hunger
  (cover < θ_h / 2).
- **Dues and arrears.**
  - Serf plots owe labour services; customary and free plots owe nominal UA. Dues at t = 0 are the
    corner's dues share of mean output per farm acre.
  - Arrears are repaid only out of grain above the year's food and seed. Undelivered services become
    arrears at the wage.
- **φ** was re-centred from 0.8 to 0.45 before any pattern run. Rent was about a third of gross output, and
  the bid does not cost the bidder's own labour.
- **Auctions** are vectorised: K bidders are sampled per offered plot and resolved sequentially (numba) with
  the w_max cap.
- **Plague recurrence hazard** is the per-locality figure, 0.10 a year (SRC-D: a local return interval of
  about 10 years), not the national count of plague years (0.22), because the region is one locality. With
  the national figure, a pandemic plus its recurrences drove the population to about 13% of its peak,
  against the historical plateau of about 50%.
- **Pattern-definition constants** (H3 year 300, H6 tolerance 8 points, H7 100 years, H8 10% deficit, H11 ×2
  and ×1.5 over 250 years, cycle smoothing 25 years and minimum gap 100 years) are in `CONST`, as the spec
  fixes them. They are not swept.
