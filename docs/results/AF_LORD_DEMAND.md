# D-21 (lord demand) tested on the audit-fixes model

Branch `audit-fixes-lord-demand` = `audit-fixes` (D-6) + the D-21 extraction rule only: dues = the lord's customary
consumption + reserve shortfall − other income; remitted when over, levied only when short; satiated lords let demesne.
None of D-7..D-20 (tithe estates, taxes, pasture, ale, servants, town, open economy, etc.) is present.

Same 300 unfiltered prior draws and seeds as `vw_audit` (DRAW_SEED 20261130), arm (a), English corner, N = 1,000,
600 years, plague on, two-part viability. Full table: `vw_af_demand_compare.md`; script `scripts/compare_af_demand.py`.

| | audit-fixes | + D-21 |
|---|---|---|
| Prior draws viable | 0.687 | 0.653 (22 lost, 12 gained; paired sign test p ≈ 0.12) |
| Centre, 10 seeds | 10/10 | 10/10 |
| Plague trough ÷ pre-plague (viable, median) | 0.43 | 0.43 |
| Population 300 yr after ÷ pre-plague | 0.81 | 0.84 |
| Grain-wage rise after the plague, prior median / centre | ×4.1 / ×5.7 | ×2.9 / ×2.3 |
| Rent per acre after ÷ before, centre | 0.52 | 0.75 |
| Withholding events (prior median) | 214 | 0 |
| Tenant flights (prior median) | 387 | 216 |
| Marriage age before / after, celibacy | 24.5 / 20.7, 9% | 24.7 / 20.8, 10% |

Reading: the rule does not raise viability on this model either (a small, non-significant fall). It removes
withholding entirely and halves flight, because lords no longer press dues past what they need. The post-plague grain
wage rise at the centre falls from ×5.7 to ×2.3 and rents fall less, closer to the historical doubling of real wages.
