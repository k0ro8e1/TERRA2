# Theoretical commitments to keep open

These are choices the model makes, or targets it checks against, that rest on contested historical claims. They are
provisional. The model is not committed to the theories behind them, and each should be revisited before results are
read as support for those theories. Citations are from memory unless marked otherwise and should be checked before
being relied on.

## 1. Medieval marriage age and the European Marriage Pattern (EMP)

**Where it enters the model.**
- `marr_age_peasant` 26 (24–27) and `marr_age_prolet` 23 (21–24), grade B, from Levine.
  - Since D-23 neither drives marriage or celibacy. `marr_age_prolet`, `celibacy_peasant` and `celibacy_prolet`
    are checks only.
  - `marr_age_peasant` remains only where Levine's statistics are defined at his age: marital fertility per
    fertile year, the young-adult death rate calibrated on marriages broken by death, and the start-up cohort.
    These are remaining dependencies on his ages.
- D-22 reported the centre marriage age of about 24 as falling "inside Levine's 24–27".
- `marr_age_ready` (about 20, colonial America) frames late marriage in England as a response to scarce land.

**Why the evidence is not compelling enough to target.**
- There are no parish registers before 1538. Medieval marriage ages are inferred indirectly: manorial court rolls
  and merchet, the 1377–81 poll taxes (shares unmarried and in service), and inheritance timing.
- Levine's ages rest mainly on early-modern reconstitution. Carrying them back before 1348 is an assumption.
- Views differ on the pre-plague pattern:
  - Razi (Halesowen) argued for early marriage before the Black Death and later marriage after it.
  - Smith, Poos (Essex) and others argued that a late-marriage, high-service, north-west European pattern already
    existed in later-medieval England, and possibly earlier.
  - Goldberg (York) and de Moor and van Zanden ("girl power") tie later female marriage to women's
    post-plague wage and service opportunities.
  - Dennison and Ogilvie question whether the EMP was distinctive, or caused growth, and how far the evidence for
    its medieval origins goes.

**What follows for the model.**
- Marriage-age figures are a check with wide uncertainty, not a calibration target. A plausible pre-plague range
  might run from the late teens to the mid-20s.
- The model should not be tuned so that late marriage appears. Whether it emerges, and when, is a result.
- The seniority rule in D-22 is a mechanism (savings needed to set up a holding), not a device to hit Levine's
  numbers. Without it, the centre age is about 22. Both versions stay available (`Config.seniority`).
- Results that show late marriage, or a post-plague rise in marriage age, should not be presented as confirming
  the EMP while these inputs carry its assumptions.

## 2. Servants by sex: women in pasture and dairy, men in arable (D-12, on the `lord-demand` lineage)

**The decision.** In `servants-sexes` (D-12), a host's demand for women servants is the herding and dairy share of
its labour, and its demand for men servants is the arable share. This is a clean split by sex.

**Why it is a theoretical commitment.** That split is the mechanism of one EMP account. In Voigtländer and Voth, and
in the broader "girl power" argument:
- women had a comparative advantage in pastoral and dairy work;
- the post-plague shift to pasture raised demand for women's labour and service;
- that delayed women's marriage and lowered fertility.

Building the split in makes the model carry that channel. Any link it then shows from pastoral conversion to
women's service and marriage age is partly built in.

**Evidence that cuts against a clean split.**
- Women did arable work: weeding, and paid harvest work such as reaping and binding, with recorded harvest wages
  (Penn; Bardsley).
- Shepherding and much herding were men's work.
- Dairying was predominantly women's work, but that is narrower than all pasture.

**It was made provisionally and is not binding.** Alternatives to test:
- (a) servants without a sex split;
- (b) task-level sex shares with overlap, such as dairy mostly women, shepherding mostly men, harvest mixed, with
  the shares as ev parameters;
- (c) the current split, as one arm.

Comparing (a), (b) and (c) would show how much of any EMP-like result comes from this choice.

**Status.** It is unchanged in code; this note records it. The `audit-fixes` lineage (including
`af-ld-candidate-age`) has no servants and no sexes, so it does not carry this commitment yet.
