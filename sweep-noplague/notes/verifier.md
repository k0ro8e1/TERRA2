# Independent verifier: TERRA2 no-plague viability (2026-12-01)

Runs: about 200 run() calls, scripts and raw jsonl in /home/claude/verif/. Prior: uniform over factors.json; 80 draws.
Inferred viability floor is about 0.2 of reference pop: viable min_rel >= 0.212, non-viable <= 0.197. Most failures abort at about 0.09-0.10.

| # | Verdict | Evidence |
|---|---|---|
| 1 | CONFIRMED (point estimate lower) | 57/80 viable = 71% (Wilson 61-80%). Claimed 77% is inside the CI. 4/80 died out in burn-in (RuntimeError). |
| 2 | QUALIFIED | Pattern holds: <3: 8/21 (38%); 3-4: 26/31 (84%); 4-5: 15/16 (94%); >=5: 8/8. But ys_settled is endogenous, not a lever. The yield_seed_ratio factor is inert: identical outputs at centre and at 4 draws when set to 2.9 or 4.5. Removing the town lowers ys_settled (e.g. 3.57 to 2.51) while viability holds or improves. |
| 3 | CONFIRMED | Town off rescues 10/19 non-viable (10/17 excluding burn-in extinctions; the rescued reach min_rel 0.23-1.0). It breaks 0/12 fragile viable draws. Centre with mig_resp 0.1/0.25/0.4: all viable (min_rel >= 0.99). Fragile draw d2 with mig_resp 0.25 goes from viable (0.22) to dead (0.13). |
| 4 | CONFIRMED (after seed replication) | Credit off breaks 3/12 viable (d2, d5, d7). d2 dies under credit off at 3/3 seeds and lives under credit on at 3/3. One apparent rescue (d24, 0.197 to 0.274) is seed noise: d24 with credit on is viable at 3/4 seeds/N. |
| 5 | QUALIFIED | T=800 flips 1/8 viable (d51: 0.293 to 0.119, a late collapse). N=2000 flips 1/12 (d24, borderline). Seed flips are not only borderline: d14 (aborted at 0.099) becomes viable at 0.252 under one seed; d5 and d7 (min_rel 0.37, 0.36) fail under 1 of 3 seeds. 4/14 draws are seed-unstable. |
