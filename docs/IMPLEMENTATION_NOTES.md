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
