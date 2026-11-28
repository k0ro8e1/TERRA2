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
