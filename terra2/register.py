"""TERRA v2 parameter register: the only file in which numeric constants with model meaning may appear.

Every value the model uses lives here as a ``Param`` record (spec v1.2 §3):

* ``fr``     free: screened and calibrated. **The ceiling of 40 applies to fr** (user decision, 28 Nov 2026).
* ``ev``     evidenced: sourced prior; screened and sampled over its range, never calibrated.
* ``struct`` modelling convention or threshold: swept ±50% for robustness, never calibrated.
* ``diag``   diagnostic or check target, with no tunable role.

Effective count = fr + ev whose prior spans more than ×2 + struct flagged ``sensitive`` by the pre-freeze
screen, excluding struct that define a pattern. It is reported, not capped.

Sources: SRC-A = research/sources/priors_agronomy.md; SRC-D = research/sources/priors_demography_tenure.md
(copies in docs/sources/). Confidence: A direct measurement, B secondary synthesis, C argued (no source found).
Free-parameter centres are set by the short argument in each record's note (spec §3.4 prior-width rule:
unsourced fr get ±50% around the centre).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

FR, EV, STRUCT, DIAG = "fr", "ev", "struct", "diag"
CLASSES = (FR, EV, STRUCT, DIAG)

FR_CEILING = 40          # spec v1.2 §3
EV_WIDE_RATIO = 2.0      # an ev prior wider than this counts as effectively free
STRUCT_SWEEP = 0.5       # ±50% robustness sweep
FR_UNSOURCED_WIDTH = 0.5 # unsourced fr prior: centre × (1 ± 0.5)


@dataclass
class Param:
    name: str
    cls: str
    row: str
    value: Optional[float] = None
    lo: Optional[float] = None
    hi: Optional[float] = None
    unit: str = ""
    source: str = ""
    conf: str = ""                # A / B / C for ev
    note: str = ""
    stage: str = "1a"
    variant: str = "core"         # "core" or "hh"
    defines_pattern: bool = False # struct thresholds that define a pattern (excluded from effective count)
    sensitive: bool = False       # set by the pre-freeze struct screen

    def __post_init__(self):
        if self.cls not in CLASSES:
            raise ValueError(f"{self.name}: unknown class {self.cls}")
        if self.cls == FR and self.value is not None and self.lo is None:
            w = FR_UNSOURCED_WIDTH * abs(self.value)
            self.lo, self.hi = self.value - w, self.value + w
        if self.lo is not None and self.hi is not None and self.lo > self.hi:
            raise ValueError(f"{self.name}: lo > hi")
        if self.value is not None and self.lo is not None and not (self.lo <= self.value <= self.hi):
            raise ValueError(f"{self.name}: centre {self.value} outside [{self.lo}, {self.hi}]")

    @property
    def pending(self) -> bool:
        return self.cls != DIAG and self.value is None

    @property
    def wide(self) -> bool:
        if self.cls != EV or self.lo is None or self.hi is None:
            return False
        if self.lo <= 0:
            return self.hi > 0
        return self.hi / self.lo > EV_WIDE_RATIO


@dataclass
class Register:
    params: dict = field(default_factory=dict)
    corners: dict = field(default_factory=dict)

    def add(self, p: Param) -> Param:
        if p.name in self.params:
            raise KeyError(f"duplicate parameter {p.name}")
        self.params[p.name] = p
        return p

    def __getitem__(self, name: str) -> float:
        p = self.params[name]
        if p.value is None:
            raise ValueError(f"parameter {name} has no value yet")
        return p.value

    def __contains__(self, name):
        return name in self.params

    def get(self, name: str) -> Param:
        return self.params[name]

    def select(self, variant: str = "core"):
        keep = ("core",) if variant == "core" else ("core", "hh")
        return [p for p in self.params.values() if p.variant in keep]

    def counts(self, variant: str = "core") -> dict:
        ps = self.select(variant)
        fr = sum(p.cls == FR for p in ps)
        ev = sum(p.cls == EV for p in ps)
        st = sum(p.cls == STRUCT for p in ps)
        ev_wide = sum(p.wide for p in ps)
        ev_c = sum(p.cls == EV and p.conf.startswith("C") for p in ps)
        st_sens = sum(p.cls == STRUCT and p.sensitive and not p.defines_pattern for p in ps)
        return {"fr": fr, "fr_ceiling": FR_CEILING, "ev": ev, "ev_wide": ev_wide, "ev_C": ev_c,
                "struct": st, "struct_sensitive": st_sens, "effective": fr + ev_wide + st_sens,
                "pending": sum(p.pending for p in ps)}

    def check_ceiling(self, variant: str = "core"):
        c = self.counts(variant)
        if c["fr"] > FR_CEILING:
            raise AssertionError(f"fr = {c['fr']} exceeds the ceiling of {FR_CEILING}")
        return c

    def assert_ready(self, names):
        missing = [n for n in names if self.params[n].value is None]
        if missing:
            raise RuntimeError("parameters still pending: " + ", ".join(missing))

    def to_markdown(self, variant: str = "hh") -> str:
        order = {FR: 0, EV: 1, STRUCT: 2, DIAG: 3}
        ps = sorted(self.select(variant), key=lambda p: (order[p.cls], p.row, p.name))
        out = ["| name | class | row | value | prior | unit | conf | wide | variant | source / note |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for p in ps:
            prior = "" if p.lo is None else f"{p.lo:g} – {p.hi:g}"
            val = "" if p.value is None else f"{p.value:g}"
            src = "; ".join(s for s in (p.source, p.note) if s)
            out.append(f"| {p.name} | {p.cls} | {p.row} | {val} | {prior} | {p.unit} | {p.conf} | "
                       f"{'yes' if p.wide else ''} | {p.variant} | {src} |")
        out.append("")
        for v in ("core", "hh"):
            out.append(f"**Counts ({v}):** " + ", ".join(f"{k} = {x}" for k, x in self.counts(v).items()))
            out.append("")
        return "\n".join(out)


# ------------------------------------------------------------------------------------------------
# Free parameters (spec v1.2 §3.1): 30 core + 2 HH. (name, row, centre, unit, argument for the centre)
# ------------------------------------------------------------------------------------------------
_FR = [
    ("K_N", "E1b", 40.0, "kg N/ha", "available-N pool at which yield is half of Y_max; chosen so median land "
     "(pool ≈ 60) sits at N/(N+K_N) ≈ 0.6 (SRC-A §3; SRC-A suggests 30-150 is plausible)"),
    ("pi_w", "T1", 0.25, "share", "yield loss per 100% of area missing its window; SRC-A §1 central 0.2-0.3"),
    ("second_good_labour", "T1", 115.0, "days/cloth", "person-days per broadcloth-equivalent (SRC-A §9, 70-200)"),
    ("lambda_p", "A6", 0.5, "per session", "price closes about half of the proportional excess demand per session"),
    ("c_e", "I4", 0.07, "bu/tenant/qtr", "a reeve or bailiff costs about one basket (11 bu/yr) per 40 tenants"),
    ("delta_s", "I4/I6", 0.02, "per qtr", "half-life of unrenewed enforcement and village solidarity about 9 years"),
    ("g_s", "I6", 0.1, "", "a successful withholding raises S_v by a tenth of its range"),
    ("a0", "I8", -3.0, "", "κ ≈ 0.05 for a household with full non-market access, no local leases, no cash dues"),
    ("a1", "I8", 4.0, "", "a fully landless household with no leases nearby has κ ≈ 0.73"),
    ("a2", "I8", 3.0, "", "local leases matter somewhat less than one's own loss of access"),
    ("a3", "I8", 1.0, "", "cash dues are a weaker push than either"),
    ("theta_chi", "I8", 0.5, "share", "a lord leases competitively once less than half his income is extra-economic"),
    ("phi", "I9", 0.45, "share", "rent ≈ a third of gross output (Clark), ≈ 45% of output net of seed; own labour is not costed in the bid (re-centred in 1a.4 from 0.8 before any pattern run)"),
    ("theta_rev", "I22", 0.4, "", "customary (0.5) and serf (1.0) weights pass; bilateral free tenure does not"),
    ("p_u", "B5", 0.7, "prob", "unmonitored compliance well below 1 but above a coin flip"),
    ("r_risk", "B6/B7", 0.2, "share", "risk premium on peak-season reservation wage (renamed from r_p)"),
    ("delta_h", "B6h", 0.05, "per yr", "peasant discount rate on future soil yield"),
    ("theta_h", "B6h", 0.9, "share", "hunger when less than 90% of the basket is covered"),
    ("c_m", "B6h", 1.0, "days/t", "person-days to cart and spread a tonne of manure"),
    ("theta_o", "B6o", 0.1, "share", "opportunist switches when expected market gain beats basket risk by 10%"),
    ("p0", "B9", 0.1, "share of income", "political accumulation takes a tenth of a lord's income at parity"),
    ("p1", "B9", 1.0, "", "unit elasticity to rivals' relative force"),
    ("col_cost", "B9", 5.0, "bu/acre", "about 50 clearing days per acre (SRC-A §10) at about 0.1 bu/day"),
    ("levy_eff", "B9", 0.5, "", "half of a levy or coercion outlay turns into effective pressure"),
    ("rho_l", "B9/B10", 0.05, "per yr", "lord discount rate, about the medieval land-purchase yield"),
    ("beta_b", "B11s", 2.0, "", "binding slope on F_l − r0·S_v"),
    ("c_C", "B11s", 2.0, "", "lord cohesion shifts binding as much as one unit of force"),
    ("f0", "§1.11", 0.05, "per yr", "base flight rate under full hardship and no lord cohesion"),
    ("eta_n", "D1", 1.0, "", "household formation proportional to vacant niches per candidate"),
    ("eta_w", "D2", 1.0, "", "landless formation proportional to wage opportunity"),
    ("wool_saving", "T1", 0.5, "share", "D-1: labour saved per composite unit when made from own wool (unsourced; swept)"),
]
_FR_HH = [
    ("eta_d", "D1h", 1.0, "", "servant dismissals proportional to the grain-price rise"),
    ("s_sv", "D1h", 0.6, "share", "service share of 15-24-year-olds; Kussmaul via SRC-D gives 0.6 (40-70%)"),
]

# ------------------------------------------------------------------------------------------------
# Struct constants (spec v1.2 §3.2): (name, row, value, unit, defines_pattern, note)
# ------------------------------------------------------------------------------------------------
_STRUCT = [
    ("chi_star", "B2", 0.5, "share", False, "coerced cut-off on χ"),
    ("takeoff_land", "obs", 0.5, "share", True, "market-allocated share of farmland"),
    ("takeoff_wage", "obs", 0.25, "share", True, "non-kin wage share of agricultural labour-days"),
    ("takeoff_years", "obs", 50.0, "yr", True, "consecutive years both thresholds hold"),
    ("halt_years", "obs", 50.0, "yr", True, "consecutive years below a threshold after take-off"),
    ("restrain_years", "obs", 100.0, "yr", True, "trend window for restraint"),
    ("viability_floor", "obs", 0.2, "share", True, "population floor relative to t = 0"),
    ("h4_low", "obs", 0.05, "share", True, "H4 French-type ceiling"),
    ("h4_high", "obs", 0.30, "share", True, "H4 English-type floor"),
    ("bootstrap_level", "obs", 0.95, "", True, "CI level"),
    ("n_init", "obs", 200.0, "draws", False, "prior draws per corner per arm"),
    ("lords_per_100hh", "§1.1", 1.0, "", False, ""),
    ("plots_per_hh", "§1.1", 3.0, "", False, "plots per household at t = 0 (SRC-D proposes 3)"),
    ("r_pc", "I8", 3.0, "cells", False, "lattice radius for local p_c (renamed from r_p)"),
    ("r0", "§1.11", 1.0, "F_l per unit S_v", False, "resistance offset in P_enf and binding"),
    ("w_star", "§1.11", 0.10, "share", False, "withholding trigger above custom"),
    ("custom_lag", "§1.5", 20.0, "yr", False, "years for an unresisted levy step to become custom"),
    ("H_her", "B6h", 30.0, "yr", False, "hereditary horizon, about one generation"),
    ("h_s", "B6h", 0.5, "", False, "hunger shortening of H"),
    ("h_arb", "B6h", 0.5, "", False, "arbitrary-fixity shortening of H"),
    ("kappa_min_star", "I8", 0.05, "", False, "target bound for a0_min"),
    ("dues_step", "B9", 0.05, "share", False, "levy step size (share of current dues)"),
    ("s_min", "A6", 0.05, "share of mean S", False, "price-update denominator floor"),
    ("c_max", "A6", 0.25, "share", False, "max proportional price change per session"),
    ("gamma_e", "B25", 0.5, "", False, "adaptive expectation gain, both variants"),
    ("K_bid", "I9", 10.0, "bidders", False, "bidders sampled per offered plot"),
    ("min_bidders", "I9", 2.0, "bidders", False, "minimum for a competitive lease"),
    ("w_max", "I9", 1.0, "plots/yr", False, "plots a household may win per year"),
    ("h_star_min", "D1", 0.5, "share of h*", False, "minimum holding that counts as a niche"),
    ("plague_quiet_after", "D4", 150.0, "yr", False, "years since a pandemic before the quiet regime"),
    ("compact_every", "§5", 25.0, "yr", False, "household-array compaction interval (no model meaning)"),
    ("min_holding_acres", "I7", 1.0, "acres", False, "smallest holding at t = 0 (a cottage plot)"),
    ("burn_in_years", "§1.1", 50.0, "yr", False, "pre-t0 run under arm-(0) rules, plague off (initial structure)"),
    # island-valves branch (off unless Config.trade_valve / Config.migration_valve)
    ("trade_cost", "valve", 0.25, "share", False, "transport cost each way on trade with the outside market"),
    ("emig_rate", "valve", 0.2, "per yr", False, "chance a hungry landless household emigrates in a year"),
    ("immig_rate", "valve", 0.1, "per vacant plot-yr", False, "immigrant couples per vacant settled plot per year"),
    ("immig_endow", "valve", 1.0, "share", False, "share of a year's basket and seed immigrants bring (refill-fix test)"),
    # added in Bundle 1a.2 (implementation conventions; see docs/IMPLEMENTATION_NOTES.md)
    ("days_per_subwindow", "O5", 15.0, "days", False, "working days in one peak sub-window (≈ 3 weeks)"),
    ("days_slack_quarter", "O5", 65.0, "days", False, "working days in a slack quarter"),
    ("fallow_passes", "T1", 2.0, "passes", False, "ploughings of fallow land in Q2"),
    ("child_work", "D1", 0.25, "worker-eq", False, "labour of a child relative to an adult"),
    ("child_ae", "D1", 0.5, "AE", False, "consumption of a child relative to an adult"),
    ("cand_entry_age", "D1", 15.0, "yr", False, "age at which a child becomes a marriage candidate"),
    ("fecund_end_age", "D1", 40.0, "yr", False, "end of female fecundity (Levine p. 106)"),
    ("famine_slope", "D3", 0.25, "deaths per unit shortfall", False, "famine mortality per person-year per unit basket shortfall"),
    ("ox_food_bu", "B6f", 3.3, "bu/ox", False, "grain-equivalent food from a culled ox (≈ 300k kcal)"),
    ("sheep_food_bu", "B6f", 0.4, "bu/sheep", False, "grain-equivalent food from a culled sheep"),
    ("bad_weather_mult", "E5", 0.8, "", False, "yield multiplier in a severe-failure year"),
    ("weather_local_share", "E5", 0.5, "", False, "share of yield variance that is household-specific"),
    ("reserve_subsistence", "B6", 1.0, "yr of basket", False, "grain reserve kept before selling, subsistence-first"),
    ("reserve_competitive", "B6", 0.25, "yr of basket", False, "grain reserve kept before selling, competitive"),
    ("init_children", "I7", 2.0, "per hh", False, "mean children per household at t = 0"),
    ("init_candidates", "I7", 0.5, "per hh", False, "mean unmarried adult children per household at t = 0"),
    ("improve_N", "B9", 20.0, "kg N/ha", False, "soil N added by one L-improve (marling)"),
    ("improve_cost_share", "B9", 0.5, "of col_cost", False, "cost per acre of L-improve relative to clearing"),
    ("col_block", "B9", 3.0, "plots", False, "plots opened by one L-col"),
    ("lease_out_cap", "B9", 0.1, "share of demesne/yr", False, "demesne plots an L-lease can let in one year"),
    ("coerce_step", "B9", 0.1, "share of F_l", False, "rise in F_l from one L-coerce"),
    ("hunger_sell_years", "I9", 2.0, "yr", False, "consecutive hungry years before a free holder sells a plot"),
]
# Unit conversions and calendar facts. These are not parameters: they are never swept or calibrated.
CONST = {
    "quarters": 4, "subwindows": 2, "ha_per_acre": 0.4047, "acres_per_ha": 2.4711,
    "Q1": 0, "Q2": 1, "Q3": 2, "Q4": 3, "per_100": 100, "years_per_century": 100, "bisect_iter": 60,
    "phi1": 0.6180339887, "phi2": 0.4142135624, "z90": 1.645, "life_table_age": 25, "female_share": 0.5,
    "poll_years": {29: 1.0, 31: 1.0, 32: 3.0}, "plough_quarters": 2, "abort_floor": 0.5,
    "h7_mult": 1.8, "kg_per_t": 1000, "days_per_year": 365, "tiny": 1e-3, "eps": 1e-12, "n_hh_default": 2000, "years_default": 600, "ledger_tol": 1e-9, "h8_window": 11, "min_obs": 5, "ci_lo": 2.5, "ci_hi": 97.5, "z95": 1.96, "z80": 0.8416, "h3_year": 300, "h6_tol": 0.08, "h7_years": 100,
    "h8_small": 0.1, "h11_years": 250, "h11_en": 2.0, "h11_fr": 1.5, "cyc_window": 25, "cyc_gap": 100, "hash_len": 16, "mde_base_rate": 0.05, "struct_sens": 0.1, "sobol_seeds": 3,
}

# ------------------------------------------------------------------------------------------------
# Evidenced priors (spec v1.2 §3.3): (name, row, value, lo, hi, unit, conf, source)
# ------------------------------------------------------------------------------------------------
_EV = [
    # calendar and labour (SRC-A §1)
    ("winter_share", "O5", 0.5, 0.35, 0.65, "share of sown", "B", "SRC-A §1, §6: winter and spring fields of a three-field rotation"),
    ("plough_acres_day", "T1", 1.0, 0.5, 1.0, "acres/team-day", "B-", "SRC-A §1: Fleta/Henley day's work; Langdon"),
    ("team_days_year", "T1", 170.0, 140.0, 200.0, "days/team/yr", "B-", "SRC-A §1: Langdon 1986"),
    ("acres_per_team", "T1", 110.0, 80.0, 180.0, "acres/team", "B-", "SRC-A §1; pushed low to fit team capacity"),
    ("reap_acres_day", "T1", 0.5, 0.3, 0.8, "acres/person-day", "C", "SRC-A §1: Fleta; Clark"),
    ("thresh_bu_day", "T1", 7.0, 6.0, 8.0, "bu wheat/person-day", "B-", "SRC-A §1: Clark 1987"),
    ("total_days_acre", "T1", 27.5, 15.0, 40.0, "person-days/acre cropped", "C", "SRC-A §1: all field work incl. harrowing, weeding, carting, binding"),
    ("sow_acres_day", "T1", 3.5, 2.0, 6.0, "acres/person-day", "C", "SRC-A §1, unsourced"),
    # yields and seed (SRC-A §2)
    ("Y_max_q1", "E1b", 13.0, 10.0, 15.0, "bu/acre", "C", "SRC-A §2: poor land 6-9 bu observed at saturation ≈ 0.6"),
    ("Y_max_q2", "E1b", 20.0, 16.0, 25.0, "bu/acre", "C", "SRC-A §2: median 11-13 bu (BAHS) at saturation ≈ 0.6"),
    ("Y_max_q3", "E1b", 30.0, 25.0, 45.0, "bu/acre", "C", "SRC-A §2: good land 16-20 bu (BAHS, Allen)"),
    ("quality_share_q1", "I7", 0.3, 0.2, 0.4, "share of plots", "C", "argued: equal-ish thirds, poor land at the margin"),
    ("quality_share_q3", "I7", 0.2, 0.1, 0.3, "share of plots", "C", "argued"),
    ("seed_per_acre", "T1", 2.75, 2.0, 4.0, "bu/acre", "B", "SRC-A §2: BAHS pp. 25-26"),
    ("yield_seed_ratio", "T1", 3.4, 2.9, 4.5, "ratio", "B", "SRC-A §2: BAHS; Schneider (check target)"),
    ("peasant_yield_ratio", "E1b", 0.85, 0.7, 1.0, "ratio", "C", "SRC-A §2: Campbell discussion"),
    # soil nitrogen (SRC-A §3); N is the plant-available pool in kg N/ha
    ("b_N", "E1a", 20.0, 10.0, 35.0, "kg N/ha/yr", "C", "SRC-A §3: Broadbalk Nil uptake ≈ 30 minus deposition"),
    ("a_f", "E1a", 20.0, 5.0, 40.0, "kg N/ha per fallow yr", "C", "SRC-A §3: NOT FOUND, argued"),
    ("a_l", "E1a", 30.0, 20.0, 50.0, "kg N/ha", "B", "SRC-A §3: Allen (Munro notes) Table 5, pulses"),
    ("h_offtake", "E1a", 0.5, 0.4, 0.6, "kg N/bu", "C", "SRC-A §3: 27.2 kg × 1.8% N"),
    ("manure_N_ox", "E1a", 20.0, 10.0, 35.0, "kg N recovered/head/yr", "C", "SRC-A §3: NOT FOUND, modern excretion × handling"),
    ("manure_N_sheep", "E1a", 3.0, 1.5, 5.0, "kg N recovered/head/yr", "C", "SRC-A §3: NOT FOUND, argued"),
    ("leach", "A8", 0.10, 0.05, 0.5, "per yr of pool", "C", "SRC-A §3: NOT FOUND, argued; mostly in fallow years"),
    ("erosion", "A8", 0.03, 0.005, 0.1, "per yr of pool", "C", "SRC-A §3: 1-3 kg N/ha/yr"),
    ("manured_share", "E1a", 0.12, 0.10, 0.15, "share of arable/yr", "B", "SRC-A §6: BAHS p. 23"),
    # weather (SRC-A §4)
    ("weather_cv", "E5", 0.16, 0.12, 0.25, "CV", "B-", "SRC-A §4: UCD Table 3"),
    ("weather_ar1", "E5", 0.12, 0.0, 0.3, "", "B", "SRC-A §4: UCD"),
    ("weather_fail_persist", "E5", 0.25, 0.2, 0.3, "added prob.", "B", "SRC-A §4: Schneider JEH abstract"),
    ("weather_runs_per_century", "E5", 0.5, 0.33, 1.0, "3-yr severe runs", "C", "SRC-A §4: 1315-17, 1437-39"),
    # herd (SRC-A §5, §8)
    ("oxen_per_team", "B6f", 8.0, 4.0, 8.0, "oxen", "B", "SRC-A §5: Allen (Munro); Langdon"),
    ("horse_ox_equiv", "B6f", 1.5, 1.4, 1.6, "oxen per horse", "B", "SRC-A §5: 2 horses = 3 oxen"),
    ("pasture_per_ox", "B6f", 3.0, 1.5, 6.0, "acres", "C", "SRC-A §5: NOT FOUND, dry-matter argument"),
    ("horse_share", "B6f", 0.5, 0.25, 0.75, "share of draught animals", "B", "SRC-A §5: ≈50% nationally c.1300 (Langdon)"),
    ("oats_per_horse", "B6f", 10.0, 3.0, 20.0, "bu/yr", "C", "SRC-A §5: Langdon (recalled)"),
    ("herd_growth_cattle", "B6f", 0.15, 0.10, 0.20, "per yr", "C", "SRC-A §5"),
    ("herd_growth_sheep", "B6f", 0.30, 0.25, 0.35, "per yr", "C", "SRC-A §5"),
    ("draught_replacement", "B6f", 0.17, 0.15, 0.18, "per yr", "B", "SRC-A §5: LSE wp251"),
    ("wool_per_sheep", "T1", 0.64, 0.45, 0.9, "kg/fleece", "B", "SRC-A §5: Power 1941"),
    ("sheep_per_acre", "T1", 1.0, 0.3, 2.0, "sheep/acre pasture", "C", "SRC-A §5: NOT FOUND"),
    ("m0_idle", "A2", 0.65, 0.5, 0.8, "share of working feed", "B", "SRC-A §8: NRC 1989"),
    ("manure_t_ox", "B6f", 5.0, 4.0, 6.0, "t fresh/ox-yr", "C", "SRC-A §5: 4-6 t (recalled)"),
    ("manure_t_sheep", "B6f", 1.0, 0.5, 1.5, "t fresh/sheep-yr", "C", "SRC-A §5"),
    ("tending_days", "A2", 0.1, 0.03, 0.3, "person-days/animal-day", "C", "SRC-A §8"),
    # land use (SRC-A §6)
    ("fallow_share", "T5", 0.33, 0.10, 0.5, "share of arable", "B", "SRC-A §6: three-field 1/3; Norfolk/Kent 10-25%; two-field 1/2"),
    ("legume_share_spring", "T5", 0.15, 0.10, 0.30, "share of spring field", "B", "SRC-A §6: Schneider; BAHS p. 30"),
    ("arable_share", "T5", 0.55, 0.40, 0.65, "share of farmland", "B-", "SRC-A §6: Broadberry et al. 2015"),
    ("lag_arable_pasture", "T5", 2.0, 1.0, 3.0, "yr", "B", "SRC-A §6: BAHS p. 30"),
    ("lag_pasture_arable", "T5", 1.5, 1.0, 2.0, "yr", "C", "SRC-A §6"),
    ("lag_assart", "T5", 5.0, 3.0, 10.0, "yr to full yield", "C", "SRC-A §6"),
    # storage (SRC-A §7)
    ("spoilage", "A6", 0.08, 0.03, 0.20, "per yr", "C", "SRC-A §7: NOT FOUND, FAO analogue"),
    # second good (SRC-A §9)
    ("wool_per_cloth", "T1", 36.0, 27.0, 45.0, "kg", "B-", "SRC-A §9: Carus-Wilson"),
    ("byemp_days", "T1", 75.0, 30.0, 150.0, "days/hh/yr", "C", "SRC-A §9: slack days, Clark"),
    ("second_good_share", "B3", 0.15, 0.05, 0.25, "budget share", "C", "argued: grain ≈ 75-80% of energy (SRC-A §11); rest of budget split"),
    # frontier (SRC-A §10)
    ("frontier_share", "B9", 0.10, 0.03, 0.25, "share of settled land", "C", "SRC-A §10: c.1280, argued"),
    ("clearing_days", "B9", 50.0, 20.0, 150.0, "person-days/acre", "C", "SRC-A §10"),
    # energy and basket (SRC-A §11)
    ("kcal_per_kg_grain", "E2", 3400.0, 3230.0, 3570.0, "kcal/kg", "A", "SRC-A §11"),
    ("kcal_adult_day", "E2", 2300.0, 1900.0, 2700.0, "kcal/AE/day", "B-", "SRC-A §11: Allen 2001; Dyer"),
    ("basket_grain", "B3", 11.0, 8.0, 14.0, "bu/AE/yr", "B", "SRC-A §11: derived"),
    # demography (SRC-D §1)
    ("marr_age_peasant", "D1", 26.0, 24.0, 27.0, "yr (female)", "B", "SRC-D §1: Levine pp. 105, 110"),
    ("marr_age_prolet", "D2", 23.0, 21.0, 24.0, "yr (female)", "B", "SRC-D §1: Levine p. 110"),
    ("celibacy_peasant", "D1", 0.10, 0.05, 0.16, "share", "B", "SRC-D §1: Levine; Cardiff model 0.13-0.16"),
    ("celibacy_prolet", "D2", 0.05, 0.03, 0.08, "share", "C", "SRC-D §1: Levine"),
    ("tfr_marital_peasant", "D1", 4.75, 4.25, 5.25, "births/marriage", "B", "SRC-D §1: Levine p. 106"),
    ("tfr_marital_prolet", "D2", 5.90, 5.4, 6.4, "births/marriage", "B", "SRC-D §1: Levine p. 110"),
    ("marriage_break_loss", "D1", 0.1667, 0.14, 0.2, "share of births", "B", "SRC-D §1: Levine p. 108 (applied correctly: 4.75 → 3.96)"),
    ("marriage_broken", "D1", 0.33, 0.25, 0.4, "share of marriages", "B", "SRC-D §1 / Levine p. 108: one in three broken by death before the end of fecundity"),
    ("infant_mort", "D1", 0.1667, 0.14, 0.2, "prob.", "B", "SRC-D §1: Levine p. 108"),
    ("survival_25", "D1", 0.67, 0.6, 0.72, "prob.", "B", "SRC-D §1: Levine pp. 108, 111"),
    ("e25", "D1", 30.0, 27.0, 33.0, "yr", "B", "SRC-D §1: Levine p. 108"),
    ("illegit_share", "D1", 0.02, 0.01, 0.04, "share of births", "B", "SRC-D §1: Levine pp. 108, 110"),
    ("no_male_heir", "D1", 0.4, 0.35, 0.45, "prob./generation", "B", "SRC-D §1: Levine p. 105, Wrigley"),
    # plague (SRC-D §2)
    ("pandemic_hazard", "D4", 0.005, 0.003, 0.01, "per yr", "C", "SRC-D §2: combination"),
    ("pandemic_mort", "D4", 0.45, 0.35, 0.55, "share", "B", "SRC-D §2: Broadberry et al. 46%"),
    ("recur_hazard", "D4", 0.10, 0.07, 0.15, "per yr", "B", "SRC-D §2: per-community return interval ≈ 10 yr (eh.net); the national count of plague years (0.22/yr) counts any locality, and TERRA's region is one locality (corrected in 1a.5)"),
    ("recur_mort", "D4", 0.08, 0.03, 0.20, "median share", "B", "SRC-D §2: eh.net; FTC WP 80"),
    ("plague_span", "D4", 318.0, 300.0, 340.0, "yr", "B", "England: Black Death 1348 to the last major outbreak 1665-66; after it plague is gone"),
    ("quiet_hazard", "D4", 0.075, 0.05, 0.10, "per yr", "B", "SRC-D §2: Levine p. 107 (Bottesford)"),
    ("quiet_mort", "D4", 0.05, 0.02, 0.17, "median share", "B", "SRC-D §2: Levine p. 107"),
    # holdings and tenure (SRC-D §3)
    ("villein_large", "I7", 0.22, 0.14, 0.30, "share ≥ virgate", "B", "SRC-D §3: Kanzaka via Bekar & Reed"),
    ("villein_mid", "I7", 0.31, 0.23, 0.39, "share ½-1 virgate", "B", "SRC-D §3"),
    ("free_large", "I7", 0.18, 0.08, 0.28, "share ≥ virgate", "B", "SRC-D §3"),
    ("free_mid", "I7", 0.12, 0.02, 0.22, "share ½-1 virgate", "B", "SRC-D §3"),
    ("virgate_acres", "I7", 30.0, 24.0, 32.0, "acres", "B", "SRC-D §3: Kanzaka thresholds; half-virgate 12-15 (B82 pp. 153, 305)"),
    ("landless_share0", "I7", 0.25, 0.10, 0.40, "share of hh", "C", "SRC-D §3: Bekar & Reed test 20-40%"),
    ("demesne_en", "I7", 0.33, 0.30, 0.36, "share of land", "B", "SRC-D §3: B82 pp. 247, 294"),
    ("demesne_fr", "I7", 0.11, 0.10, 0.12, "share of land", "B", "SRC-D §3: B82 pp. 243, 294"),
    ("villein_en", "I7", 0.33, 0.30, 0.36, "share of land", "B", "SRC-D §3: B82 pp. 247, 294"),
    ("cens_fr", "I7", 0.875, 0.85, 0.90, "share of land", "B", "SRC-D §3: B82 p. 294"),
    ("serf_share_villein", "I7", 0.29, 0.25, 0.33, "share of villein land", "B", "SRC-D §4: labour services 25-33% of villein rents"),
    ("arbitrary_share_en", "I22", 0.65, 0.5, 0.8, "share of customary land", "C", "SRC-D §4: 'a plurality', no number"),
    ("partible_en", "I9", 0.35, 0.10, 0.60, "prob.", "B", "SRC-D §3: Kent 45%, Odiham 34%, Kibworth < 10%"),
    ("partible_fr", "I9", 0.45, 0.20, 0.70, "prob.", "C", "SRC-D §3: NOT FOUND"),
    # dues (SRC-D §4)
    ("dues_share_en", "I7", 0.30, 0.15, 0.50, "share of output", "B", "SRC-D §4: Postan 50% vs Campbell 18-23%"),
    ("dues_share_fr", "I7", 0.10, 0.05, 0.15, "share of output", "B", "SRC-D §4: Bois via B82 p. 247"),
    ("labour_service_en", "I7", 0.29, 0.25, 0.33, "share of villein dues", "B", "SRC-D §4: Campbell pp. 36-37"),
    ("labour_service_fr", "I7", 0.02, 0.0, 0.05, "share of dues", "B", "SRC-D §4: B82 p. 244 'inconsequential'"),
    ("villein_free_rent", "I7", 1.9, 1.8, 2.0, "ratio per acre", "B", "SRC-D §4: Campbell pp. 22-23"),
    ("fine_mult_arb", "I22", 2.0, 1.0, 3.0, "× annual rent", "B", "SRC-D §4: Dyer via Campbell p. 41"),
    ("fine_mult_fixed", "I22", 0.75, 0.5, 1.0, "× annual rent", "B", "SRC-D §4"),
    ("theta_a", "B6", 1.0, 0.5, 2.0, "years of dues", "C", "SRC-D §4: Delamer 1688"),
    ("arrears_normal", "A3b", 0.06, 0.03, 0.10, "share of dues", "C", "SRC-D §4"),
    ("default_rate", "A3b", 0.02, 0.005, 0.05, "write-off share", "C", "SRC-D §4"),
    ("tithe_rate", "I7", 0.10, 0.07, 0.10, "share of gross crop", "B", "canon law: a tenth of gross produce, taken in the field; effective rate lower through custom and evasion (bounds argued)"),
    ("church_land_share", "I7", 0.26, 0.20, 0.33, "share of estates", "C", "the Church's share of Domesday landed wealth, about a quarter (Ayton and Davis 1987, Ecclesiastical wealth in England in 1086); figure from the general literature, not checked here"),
    ("alms_share", "I7", 0.10, 0.02, 0.33, "share of tithe", "C", "canonical division set a share of tithe for the poor (a third or a quarter); practice far lower; bounds argued"),
    ("subsidy_freq", "I7", 0.4, 0.2, 0.6, "share of years", "C", "lay subsidies were granted at frequent but irregular intervals in wartime (Bailey, Bucks 1327 subsidy); share of years argued"),
    ("subsidy_rate", "I7", 0.0667, 0.05, 0.10, "share of moveables", "B", "a fifteenth (6.7%) for rural vills, a tenth for towns; quotas fixed from 1334"),
    ("tax_exempt", "I7", 0.5, 0.25, 1.0, "yr of basket", "C", "moveables below an exemption were not taxed; level argued"),
    ("clerical_tenth", "I7", 0.10, 0.05, 0.10, "share of income", "C", "clergy granted tenths in convocation in subsidy years; argued"),
    ("poll_days", "I7", 1.0, 0.75, 1.5, "day wages per head", "C", "1377 poll tax 4d. per head aged 14+, about a day's wage after the plague; 1380-81 12d."),
    ("herd_days_sheep", "T1", 1.0, 0.5, 2.0, "days/sheep/yr", "C", "one shepherd to a flock of a few hundred sheep (argued)"),
    ("conv_hurdle", "T1", 0.25, 0.1, 0.5, "share of value", "C", "output lost while grass establishes or ley is broken (argued)"),
    ("ale_max", "B3", 11.5, 6.0, 14.0, "bu malt/AE/yr", "C", "about 3 pints of ale a head a day by the later 14th c. (TNA); 1 qr malt makes 95.3 gal of strong and weak ale (Slavin, via Broadberry et al.)"),
    ("fatten_bu", "B3", 2.0, 0.5, 4.0, "bu/beast/yr", "C", "grain fed to fatten cattle when it is cheap (argued)"),
    ("feed_conv", "B3", 0.15, 0.1, 0.2, "food bu per feed bu", "C", "calorific efficiency of grain fed to cattle, ~10-20% (argued)"),
    ("urban_share", "D2", 0.15, 0.10, 0.20, "share of population", "B-", "c.1300 perhaps 10% in towns over 2,000 and 5% more in small boroughs (Britnell, Urban History 1994)"),
    ("urban_fert", "D2", 0.85, 0.7, 1.0, "× rural crude birth rate", "C", "argued: later and less marriage, servants (urban graveyard)"),
    ("urban_excess_death", "D2", 0.015, 0.005, 0.02, "per yr", "C", "argued: the urban graveyard, towns needing in-migration to hold their size"),
    ("urban_prod", "T1", 1.0, 1.0, 1.5, "× rural composite technique", "C", "argued: specialised crafts"),
    ("town_days", "T1", 250.0, 200.0, 280.0, "days/worker/yr", "C", "argued: craft work all year"),
    ("mig_resp", "D2", 0.02, 0.01, 0.2, "share per unit relative gap", "C", "argued: response of rural-urban migration to the income gap"),
    ("world_sd", "A6", 0.05, 0.02, 0.10, "per yr", "C", "exogenous world composite price, log AR(1) shock (argued)"),
    ("world_rho", "A6", 0.9, 0.7, 0.98, "", "C", "persistence of world price shocks (argued)"),
    ("wool_value_share", "T1", 0.35, 0.25, 0.5, "share of cloth value", "C", "raw wool's share of a woollen cloth's value (argued); England exported 25-45k sacks (165 kg) a year c.1280-1340"),
    ("lord_share_import", "B9", 0.25, 0.1, 0.4, "share of lords' spending", "C", "imported wine, spices, silks (Dyer, aristocracy as consumers: heavy outlay on wine, spices, fabrics; shares argued)"),
    ("lord_share_service", "B9", 0.25, 0.1, 0.4, "share of lords' spending", "C", "building, servants, retinue (Dyer; shares argued)"),
    ("dairy_bu_acre", "T1", 1.5, 0.5, 2.5, "bu-equiv/acre pasture/yr", "C", "argued: a cow of c.100-150 gal a year on about 2 acres, c.300-400k kcal; milk, butter, cheese"),
    ("dairy_days_acre", "T1", 4.0, 2.0, 8.0, "days/acre pasture/yr", "C", "argued: milking, butter and cheese making, largely women's work"),
    ("brew_days_bu", "T1", 0.25, 0.1, 0.5, "days/bu malt", "C", "argued: malting and brewing, an alewife's brew of about a quarter of malt taking a day or two"),
    ("maint_days_acre", "T1", 3.0, 1.0, 6.0, "days/acre held/yr", "C", "argued: hedging, ditching, fencing, carting manure, repairs in the slack season"),
    ("maint_loss", "T1", 0.10, 0.03, 0.2, "yield share", "C", "argued: next year's crop lost if upkeep is wholly left undone"),
    ("risk_free_rate", "A3b", 0.10, 0.05, 0.15, "per yr", "C", "Nicolussi-Köhler (Tirol 1287-1471) WP: risk-free loans assumed ≈10%, trade loans 20-28% (fn 39: Clark 1988, 2005; Bell/Brooks/Moore 2009); bounds argued"),
    ("marr_age_ready", "D1", 20.0, 19.0, 22.0, "yr (female)", "B", "age at marriage where land is abundant: colonial America ≈20 vs England 25-26 (Haines 1996; Wells 1992)"),
    ("status_weight_customary", "I22", 0.5, 0.3, 0.7, "", "C", "spec convention; no source"),
    ("c_court", "I22", 0.25, 0.05, 0.6, "prob.", "C", "SRC-D §7: qualitative only"),
    # leases (SRC-D §5)
    ("lease_mean_en", "I9", 25.0, 21.0, 30.0, "yr", "B", "SRC-D §5: Cooper in B82 pp. 162-163"),
    ("lease_mean_fr", "I9", 8.0, 6.0, 9.0, "yr", "B", "SRC-D §5: Cooper p. 164"),
    # prices (SRC-D §6)
    ("pi_mu_quiet", "A6", 0.002, -0.003, 0.007, "per yr", "B-", "SRC-D §6: MeasuringWorth decadal table"),
    ("pi_mu_high", "A6", 0.014, 0.010, 0.020, "per yr", "B-", "SRC-D §6: 16th-c. regime"),
    ("pi_sd", "A6", 0.005, 0.003, 0.010, "per yr", "C", "SRC-D §6: trend component only"),
    ("pi_regime_years", "A6", 40.0, 20.0, 60.0, "yr", "C", "SRC-D §6: Markov regime persistence"),
    # lords and enclosure
    ("lord_maint", "B9", 10.0, 5.0, 20.0, "baskets/yr", "C", "argued: a household of servants and horses"),
    ("F_l0", "B11s", 1.0, 0.5, 2.0, "per tenant", "C", "argued, relative to r0"),
    ("S_v0", "I7", 0.5, 0.2, 0.8, "", "C", "same in both corners (spec §3.4)"),
    ("C_l", "I7", 0.5, 0.2, 0.8, "", "C", "same in both corners (spec §3.4)"),
    ("s_enc", "I9x", 0.25, 0.15, 0.35, "share of customary land", "B", "SRC-A §6: open fields 55% (1500) to 25-30% (1700s)"),
    ("enclosure_year", "I9x", 300.0, 100.0, 500.0, "yr after t = 0", "C", "drawn, not calendar-timed"),
]
_EV_HH = [
    ("service_entry_age", "D1h", 14.0, 12.0, 16.0, "yr", "C", "SRC-D §1: Dutch analogue 13-15"),
    ("service_years", "D1h", 8.0, 4.0, 12.0, "yr", "B", "SRC-D §1: Levine p. 92"),
]

# Check targets and diagnostics (not tunable).
_DIAG = [
    ("m1_work", "A2", 0.5, "share of maintenance", "SRC-A §8: implied by m0 ((1-m0)/m0); kept as a check"),
    ("replacement_peasant", "D1", 1.2, "per generation", "SRC-D flag: Levine p. 108 corrected (printed 1.15)"),
    ("replacement_prolet", "D2", 1.58, "per generation", "Levine p. 111"),
    ("laslett_hh_size", "H10", 4.75, "persons", "Laslett 1969: '4.75 or a little below' (SRC-D §8)"),
    ("chippenham_half_virgate", "H7", 15.0, "acres", "B82 p. 305"),
    ("chippenham_27ac_share_1540", "H7", 22 / 42, "share", "B82 p. 305"),
    ("h11_rent_wage_target", "H11", 3.0, "ratio rise", "Clark 2002 Tables 7-8 via SRC-D (2.5-6)"),
]
_KING_DAVENANT = {0.1: 0.3, 0.2: 0.8, 0.3: 1.6, 0.4: 2.8, 0.5: 4.5}   # Davenant 1699 (SRC-D §6)


def build_stage1a() -> Register:
    R = Register()
    for n, row, v, unit, note in _FR:
        R.add(Param(n, FR, row, value=v, unit=unit, note=note, source="centre argued in 1a.1"))
    for n, row, v, unit, note in _FR_HH:
        R.add(Param(n, FR, row, value=v, unit=unit, note=note, source="centre argued in 1a.1", variant="hh"))
    for n, row, v, unit, pat, note in _STRUCT:
        R.add(Param(n, STRUCT, row, value=v, unit=unit, note=note, defines_pattern=pat,
                    source="spec v1.2 §3.2"))
    for n, row, v, lo, hi, unit, conf, src in _EV:
        R.add(Param(n, EV, row, value=v, lo=lo, hi=hi, unit=unit, conf=conf, source=src))
    for n, row, v, lo, hi, unit, conf, src in _EV_HH:
        R.add(Param(n, EV, row, value=v, lo=lo, hi=hi, unit=unit, conf=conf, source=src, variant="hh"))
    for n, row, v, unit, src in _DIAG:
        R.add(Param(n, DIAG, row, value=v, unit=unit, source=src))
    R.corners = {
        "fr": {"demesne": "demesne_fr", "customary": "cens_fr", "fixity": "fixed", "dues": "dues_share_fr",
               "labour_service": "labour_service_fr", "partible": "partible_fr", "lease_mean": "lease_mean_fr"},
        "en": {"demesne": "demesne_en", "customary": "villein_en", "fixity": "arbitrary_share_en",
               "dues": "dues_share_en", "labour_service": "labour_service_en", "partible": "partible_en",
               "lease_mean": "lease_mean_en"},
    }
    R.king_davenant = dict(_KING_DAVENANT)  # type: ignore[attr-defined]
    return R


if __name__ == "__main__":
    import sys
    reg = build_stage1a()
    if "--markdown" in sys.argv:
        print(reg.to_markdown("hh"))
    else:
        for v in ("core", "hh"):
            print(v, reg.counts(v))
