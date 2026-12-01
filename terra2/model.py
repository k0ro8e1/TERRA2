"""TERRA v2 Stage 1a model: world building and the annual cycle (spec v1.2 §1).

Year t runs Q4 (winter sowing) → Q1 (slack) → Q2 (spring sowing, fallow ploughing) → Q3 (harvest), then the
Michaelmas annual step. Markets, labour sessions, consumption and dues settlement are quarterly; soil, herd,
demography, κ, lords and tenure are annual (two clocks, §1.1).

Institutions (lords, tenure, leases, resistance, enclosure, κ) live in ``institutions.py`` and are called
from here. All numbers with model meaning come from the register (``self.p``) or ``CONST``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from types import SimpleNamespace

import numpy as np

from .register import CONST, build_stage1a
from .state import (Households, Plots, Lords, rng_streams, NO_HOLDER,
                    USE_ARABLE, USE_PASTURE, USE_WASTE,
                    ST_SERF, ST_CUSTOMARY, ST_FREE, ST_DEMESNE, ST_LEASE_NEG, ST_LEASE_COMP, ST_VACANT,
                    FIX_FIXED, FIX_ARBITRARY, RULE_SUB, RULE_COERCED, RULE_COMP,
                    CAT_SERF, CAT_CUSTOMARY, CAT_FREE, CAT_LEASE, CAT_LANDLESS, POP_CATEGORIES)
from .ledgers import Ledgers
from . import institutions as inst
from . import market as mkt
from . import credit
from . import church
from . import taxation
from . import land_use
from . import service
from . import town
from . import external

EPS = CONST["eps"]
Q = CONST["quarters"]
SW = CONST["subwindows"]
A2H = CONST["acres_per_ha"]
H2A = CONST["ha_per_acre"]
Q4, Q1, Q2, Q3 = CONST["Q4"], CONST["Q1"], CONST["Q2"], CONST["Q3"]
QUARTER_ORDER = (Q4, Q1, Q2, Q3)
# goods sessions left before the next harvest, this one included (Q3's pre-harvest session is set to 1 inline)
SESSIONS_LEFT = {q: len(QUARTER_ORDER) - i for i, q in enumerate(QUARTER_ORDER)}
SESSIONS_LEFT[Q3] = len(QUARTER_ORDER) + 1     # post-harvest session: a full year of sessions ahead


@dataclass
class Config:
    """Experiment switches (spec §4). Defaults give the arm-(L) English-type baseline."""
    arm: str = "L"                 # "none" (1a.2: no lords), "0", "L", "a", "d", "ad"
    corner: str = "en"             # "en" or "fr"
    n_hh: int = CONST["n_hh_default"]
    years: int = CONST["years_default"]
    seed: int = 0
    market_live: bool = True       # False = 1a.2 stub (posted prices never move)
    plague: bool = True
    soil_frozen: bool = False      # H6, SI
    herd_feed_link: bool = True    # N10 switch-off
    null: str = ""                 # "", "N1", "N1b", "N2"
    freeze_sigma: bool = False     # H3 mediator
    freeze_pc: bool = False        # H3 mediator
    kappa_min: bool = False        # H3 start
    equalise: bool = False         # H4 switch-off: tenure, demesne and fixity equalised across corners
    stocks_unlimited: bool = False # H8 null
    force_failure_year: int = -1   # N10 unit check
    extraction_mult: float = 1.0   # F2 unit check
    overrides: dict = field(default_factory=dict)
    ua_scale: float = 1.0          # UA-rescaling invariance check
    trade_valve: bool = False      # island-valves: outside grain/cloth market at t0 terms less transport
    open_economy: bool = True      # D-14: exogenous world market (supersedes trade_valve)
    demand_extraction: bool = True # D-21: dues follow the lord's demand (consumption + stock)
    migration_valve: bool = False  # island-valves: emigration of hungry landless, immigration to vacancies
    migration_mode: str = "both"   # island-split: "both", "out" (emigration only), "in" (immigration only)
    refill_uncap: bool = False     # refill-fix: niche availability above 1 raises the marriage hazard
    lord_spend: bool = True        # D-3: lords spend grain above their reserve on the composite
    credit: bool = True            # D-3: grain loans
    land_use_live: bool = True     # D-10: arable/pasture conversion
    refill_bid: bool = False       # refill-fix: forming couples bid for vacant plots in the leasing arms
    record_hh: bool = False
    burn_in: bool = True


def _bisect(f, lo, hi, iters):
    for _ in range(iters):
        mid = (lo + hi) * 0.5
        fm = f(mid)
        lo = np.where(fm > 0, mid, lo)
        hi = np.where(fm > 0, hi, mid)
    return (lo + hi) * 0.5


class Model:
    def __init__(self, cfg: Config, register=None):
        self.cfg = cfg
        self.R = register or build_stage1a()
        vals = {n: p.value for n, p in self.R.params.items()}
        vals.update(cfg.overrides)
        self.p = SimpleNamespace(**vals)
        self.rng = rng_streams(cfg.seed)
        self.lords_on = cfg.arm != "none"
        self.year = 0
        self.L = Ledgers()
        self.events = []
        self._build_world()
        self.rec = {k: [] for k in self.RECORD_KEYS}
        self.arm_now = cfg.arm
        self.pop_start = self.pop0          # viability-window: viability is measured from here
        self.burn = {"pop": np.zeros(0), "yield_seed": np.zeros(0)}
        if cfg.burn_in and self.p.burn_in_years > 0:
            self._burn_in()

    # ------------------------------------------------------------------ helpers
    def _corner(self, key):
        return getattr(self.p, self.R.corners[self.cfg.corner][key])

    def lo_hi(self, name):
        q = self.R.get(name)
        return q.lo, q.hi

    def ysat(self, N):
        return N / (N + self.p.K_N)

    # ------------------------------------------------------------------ world building
    def _build_world(self):
        p, rng, cfg = self.p, self.rng["init"], self.cfg
        nh = cfg.n_hh
        # holdings at t = 0 ------------------------------------------------------------------
        landless = rng.random(nh) < p.landless_share0
        holders = np.flatnonzero(~landless)
        demesne = self._corner("demesne") if self.lords_on else 0.0
        customary = self._corner("customary") if self.lords_on else 0.0
        if cfg.equalise and self.lords_on:   # H4 switch-off: both corners take the mean of the two
            demesne = (p.demesne_en + p.demesne_fr) * 0.5
            customary = (p.villein_en + p.cens_fr) * 0.5
        free_share_land = max(1.0 - demesne - customary, 0.0)
        tenant_land = customary + free_share_land
        p_cust_holder = customary / tenant_land if tenant_land > 0 else 0.0
        is_cust = rng.random(holders.size) < p_cust_holder if self.lords_on else np.zeros(holders.size, bool)
        # holding size classes (Kanzaka via SRC-D): large ≥ virgate, mid ½-1 virgate, small < ½
        v = p.virgate_acres
        u = rng.random(holders.size)
        lg = np.where(is_cust, p.villein_large, p.free_large)
        md = np.where(is_cust, p.villein_mid, p.free_mid)
        acres = np.where(u < lg, v * (1.0 + rng.random(holders.size) * 0.5),
                         np.where(u < lg + md, v * (0.5 + rng.random(holders.size) * 0.5),
                                  v * 0.5 * rng.random(holders.size)))
        acres = np.maximum(acres, p.min_holding_acres)
        A_hh = acres.sum()
        A_total = A_hh / max(1.0 - demesne, EPS)
        n_plots_target = int(p.plots_per_hh * nh)
        plot_size = A_total / n_plots_target
        k_plots = np.maximum(1, np.rint(acres / plot_size)).astype(np.int64)
        n_dem = int(np.rint(A_total * demesne / plot_size)) if self.lords_on else 0
        n_settled = int(k_plots.sum()) + n_dem
        n_front = int(np.rint(p.frontier_share * n_settled)) if self.lords_on else 0
        n_plots = n_settled + n_front
        side = int(np.ceil(np.sqrt(n_plots)))
        P = Plots.empty(n_plots, side)
        self.side = side
        # estates: Voronoi cells around lord seeds on the settled part of the lattice ----------
        n_l = max(1, int(np.rint(nh * p.lords_per_100hh / CONST["per_100"]))) if self.lords_on else 1
        self.n_lords = n_l
        cells = np.arange(n_settled)
        cx, cy = cells % side, cells // side
        seeds = rng.choice(n_settled, n_l, replace=False)
        sx, sy = seeds % side, seeds // side
        d2 = (cx[:, None] - sx[None, :]) ** 2 + (cy[:, None] - sy[None, :]) ** 2
        est = d2.argmin(axis=1)
        dist = d2[np.arange(n_settled), est]
        order = np.lexsort((dist, est))
        # quality and use
        q = rng.random(n_plots)
        quality = np.where(q < p.quality_share_q1, 0, np.where(q < 1.0 - p.quality_share_q3, 1, 2))
        P.quality[:] = quality
        P.area[:] = plot_size
        P.estate[:n_settled] = est
        P.estate[n_settled:] = rng.integers(0, n_l, n_front) if n_front else 0
        P.use[:] = np.where(rng.random(n_plots) < p.arable_share, USE_ARABLE, USE_PASTURE)
        if n_front:
            P.use[n_settled:] = USE_WASTE
            P.quality[n_settled:] = 0
        # assign plots: per estate, demesne first (nearest the manor), then holders in order
        hh_order = rng.permutation(holders.size)
        dem_quota = np.bincount(est, minlength=n_l) * (n_dem / max(n_settled, 1))
        ptr_h, slot = 0, 0
        holder_of = np.full(n_plots, NO_HOLDER, dtype=np.int64)
        is_dem = np.zeros(n_plots, dtype=bool)
        cust_of_plot = np.zeros(n_plots, dtype=bool)
        e_bounds = np.searchsorted(est[order], np.arange(n_l + 1))
        remaining = list(np.repeat(hh_order, k_plots[hh_order]))
        rem_i = 0
        for e in range(n_l):
            idx = order[e_bounds[e]:e_bounds[e + 1]]
            nd = int(np.rint(dem_quota[e]))
            is_dem[idx[:nd]] = True
            for c in idx[nd:]:
                if rem_i < len(remaining):
                    j = remaining[rem_i]
                    holder_of[c] = holders[j]
                    cust_of_plot[c] = is_cust[j]
                    rem_i += 1
                else:
                    is_dem[c] = True
        # households --------------------------------------------------------------------------
        H = Households(int(nh * CONST["quarters"]))
        idx = H.add(nh)
        H.adults[idx] = 2
        H.children[idx] = rng.poisson(p.init_children, nh)
        H.cands[idx] = rng.poisson(p.init_candidates, nh)
        H.cands_f[idx] = rng.binomial(H.cands[idx], CONST["female_share"])
        H.formed[idx] = -rng.integers(0, int(p.fecund_end_age - p.marr_age_peasant) + 1, nh)
        H.cover[idx] = 1.0
        H.kappa[idx] = 0.0
        H.fec_until[idx] = H.formed[idx] + int(p.fecund_end_age - p.marr_age_peasant)
        self.H = H
        P.holder[:] = holder_of
        if self.lords_on:
            serf_share = self._corner("labour_service")
            u2 = rng.random(n_plots)
            P.status[:] = np.where(is_dem, ST_DEMESNE,
                                   np.where(holder_of == NO_HOLDER, ST_VACANT,
                                            np.where(cust_of_plot, np.where(u2 < serf_share, ST_SERF, ST_CUSTOMARY),
                                                     ST_FREE)))
            if cfg.corner == "en" and not cfg.equalise:
                arb = rng.random(n_plots) < p.arbitrary_share_en
                P.fixity[:] = np.where((P.status == ST_SERF) | ((P.status == ST_CUSTOMARY) & arb),
                                       FIX_ARBITRARY, FIX_FIXED)
            elif cfg.equalise:
                arb = rng.random(n_plots) < p.arbitrary_share_en * 0.5
                P.fixity[:] = np.where(((P.status == ST_SERF) | (P.status == ST_CUSTOMARY)) & arb,
                                       FIX_ARBITRARY, FIX_FIXED)
        else:
            P.status[:] = np.where(holder_of == NO_HOLDER, ST_VACANT, ST_FREE)
        if n_front:
            P.status[n_settled:] = ST_VACANT
            P.holder[n_settled:] = NO_HOLDER
        self.n_settled = n_settled
        self.P = P
        # home cells: first plot of each holder; landless get a random settled cell
        first = np.full(H.cap, -1, dtype=np.int64)
        hp = np.flatnonzero(P.holder >= 0)
        first[P.holder[hp[::-1]]] = P.cell[hp[::-1]]
        H.home[idx] = np.where(first[idx] >= 0, first[idx], rng.integers(0, n_settled, nh))
        # soil at its rotation steady state ----------------------------------------------------
        self.N_eq = self._soil_equilibrium()
        P.N[:] = self.N_eq[P.quality]
        # prices and wages ---------------------------------------------------------------------
        self.work_days_year = p.days_per_subwindow * SW * len((Q4, Q2, Q3)) + p.days_slack_quarter
        family_ae = 2 + p.child_ae * p.init_children
        self.w0 = p.basket_grain * family_ae / self.work_days_year
        self.pg, self.pc = 1.0, p.second_good_labour * self.w0
        self.pc0 = self.pc
        external.init_world(self)
        self.wg_weight = 1.0 - p.second_good_share
        self.wc_weight = p.second_good_share / self.pc
        self.wage = self.w0
        self.P_level, self.pi_regime = cfg.ua_scale, 0
        # herd at target ----------------------------------------------------------------------
        self._annual_aggregates()
        H.oxen[idx] = self.ox_target[idx]
        H.sheep[idx] = self.sheep_cap[idx]
        H.grain[idx] = p.basket_grain * self._ae(idx) * p.reserve_subsistence + self.seed_need[idx]
        # lords and dues -----------------------------------------------------------------------
        self.Lr = Lords.empty(n_l)
        self.Lr.oxen = np.zeros(n_l)
        self.Lr.sheep = np.zeros(n_l)
        self.Lr.wool = np.zeros(n_l)
        self.Lr.cloth = np.zeros(n_l)
        self.Lr.hired_days = np.zeros(n_l)
        self.Lr.service_days = np.zeros(n_l)
        self.Lr.credit = np.zeros(n_l)
        self.Lr.outlay = np.zeros(n_l)   # audit-fixes (#8): grain lords have committed to pay out as service wages
        self.Lr.wage_paid = np.zeros(n_l)
        self.Lr.wage_last = None        # lords spend from their second year, once they know their wage bill
        self.S_v0 = p.S_v0
        self.S_v = np.full(n_l, p.S_v0)
        self.C_l = p.C_l
        if self.lords_on:
            inst.init_lords(self)
        # weather and plague state ----------------------------------------------------------
        self.z = 0.0
        self.bad = False
        self.fail_prev = False
        self.p_bad = self._p_bad()
        self.ysp = -1                                   # no plague before the first pandemic (SRC-D §2)
        town.init_town(self)
        self.pop0 = float(H.persons().sum()) + self.T.pop
        self.hh_cat_prev = np.zeros(H.cap, dtype=np.int64)
        self._recategorise()
        self.L.population.open(self._pop_by_cat())
        inst.init_kappa(self)

    def _burn_in(self):
        """Run the world forward under arm-(0) rules with plague off, so that household structure, soil and
        prices start from the regime's own state rather than from the t = 0 draw (spec §1.1, R2-H10)."""
        plague = self.cfg.plague
        self.cfg.plague = False
        self.arm_now = "0" if self.lords_on else "none"
        for _ in range(int(self.p.burn_in_years)):
            self.step()
        self.cfg.plague = plague
        self.arm_now = self.cfg.arm
        self.burn = {"pop": np.asarray(self.rec["pop"], float), "yield_seed": np.asarray(self.rec["yield_seed"], float)}
        self.year = 0
        self.events = []
        self.rec = {k: [] for k in self.RECORD_KEYS}
        self.pop0 = float(self.H.persons()[self.H.alive[: self.H.n]].sum()) + self.T.pop
        self.pending_niche = np.zeros(0, dtype=np.int64)
        self.pending_parent = np.zeros(0, dtype=np.int64)
        inst.after_burn_in(self)

    def _soil_equilibrium(self):
        """Steady-state available N per quality class under the rotation, with herds at target."""
        p = self.p
        f = p.fallow_share
        ox_per_acre = p.oxen_per_team / p.acres_per_team
        pasture_per_arable = (1.0 - p.arable_share) / max(p.arable_share, EPS)
        sheep_per_acre = max(pasture_per_arable - ox_per_acre * p.pasture_per_ox, 0.0) * p.sheep_per_acre
        manure_ha = (ox_per_acre * p.manure_N_ox + sheep_per_acre * p.manure_N_sheep) * A2H
        inputs = (p.b_N + p.a_f * f + p.a_l * p.legume_share_spring * (1.0 - f) * (1.0 - p.winter_share)
                  + manure_ha)
        ymax = np.array([p.Y_max_q1, p.Y_max_q2, p.Y_max_q3]) * p.peasant_yield_ratio
        loss, K = p.leach + p.erosion, p.K_N

        def g(N):
            return inputs - p.h_offtake * ymax * N / (N + K) * (1.0 - f) * A2H - loss * N

        nq = ymax.size
        return _bisect(g, np.zeros(nq), np.full(nq, inputs / max(loss, EPS) + K), CONST["bisect_iter"])

    def _p_bad(self):
        p = self.p
        target = p.weather_runs_per_century / CONST["years_per_century"]
        f = lambda x: target - x * (x + p.weather_fail_persist) ** 2
        return float(_bisect(lambda x: np.asarray(f(x)), np.zeros(1), np.ones(1) * 0.5, CONST["bisect_iter"])[0])

    # ------------------------------------------------------------------ aggregates
    def _ae(self, idx):
        H = self.H
        # D-12: servants eat where they serve
        return H.adults[idx] + np.maximum(H.cands[idx] - H.serv[idx], 0) + H.serv_in[idx] + H.celibs[idx] \
            + self.p.child_ae * H.children[idx]

    def _workers(self, idx):
        H = self.H
        # D-12: and work where they serve
        return H.adults[idx] + np.maximum(H.cands[idx] - H.serv[idx], 0) + H.serv_in[idx] + H.celibs[idx] \
            + self.p.child_work * H.children[idx]

    def _rotation(self):
        """Per arable plot: 0 fallow, 1 winter, 2 spring, for this year."""
        p, P, y = self.p, self.P, self.year
        k = max(2, int(np.rint(1.0 / max(p.fallow_share, EPS))))
        i = np.arange(P.n)
        fal = ((i + y) % k) == 0
        u = (i * CONST["phi1"] + y * CONST["phi2"]) % 1.0
        rot = np.where(fal, 0, np.where(u < p.winter_share, 1, 2))
        return np.where(P.use == USE_ARABLE, rot, -1)

    def _annual_aggregates(self):
        """Areas by use and crop for every household and every lord (demesne)."""
        P, H, p = self.P, self.H, self.p
        self.rot = self._rotation()
        if hasattr(self, "mine"):
            self.rot = np.where((self.rot == 0) & self.mine, 2, self.rot)
        hold = P.holder >= 0
        hi = np.where(hold, P.holder, 0)
        cap = H.cap
        A = P.area * hold
        self.A_win = np.bincount(hi, A * (self.rot == 1), cap)
        self.A_spr = np.bincount(hi, A * (self.rot == 2), cap)
        self.A_fal = np.bincount(hi, A * (self.rot == 0), cap)
        self.A_ara = self.A_win + self.A_spr + self.A_fal
        self.A_pas = np.bincount(hi, A * (P.use == USE_PASTURE), cap)
        dem = (P.status == ST_DEMESNE)
        nl = max(self.n_lords, 1)
        Ad = P.area * dem
        self.D_win = np.bincount(P.estate, Ad * (self.rot == 1), nl)
        self.D_spr = np.bincount(P.estate, Ad * (self.rot == 2), nl)
        self.D_fal = np.bincount(P.estate, Ad * (self.rot == 0), nl)
        self.D_ara = self.D_win + self.D_spr + self.D_fal
        self.D_pas = np.bincount(P.estate, Ad * (P.use == USE_PASTURE), nl)
        self.ox_target = self.A_ara * p.oxen_per_team / p.acres_per_team
        cap_ox = self.A_pas / p.pasture_per_ox
        self.ox_target = np.minimum(self.ox_target, cap_ox + self.A_fal / p.pasture_per_ox)
        self.sheep_cap = np.maximum(self.A_pas - self.ox_target * p.pasture_per_ox, 0.0) * p.sheep_per_acre
        self.seed_need = (self.A_win + self.A_spr) * p.seed_per_acre

    # ------------------------------------------------------------------ weather and plague
    def _weather(self):
        p, rng = self.p, self.rng["weather"]
        sig = p.weather_cv
        sr = sig * np.sqrt(1.0 - p.weather_local_share)
        sl = sig * np.sqrt(p.weather_local_share)
        rho = p.weather_ar1
        self.z = rho * self.z + np.sqrt(1.0 - rho * rho) * rng.standard_normal()
        pb = self.p_bad + (p.weather_fail_persist if self.fail_prev else 0.0)
        self.bad = rng.random() < pb
        W = np.exp(sr * self.z - sr * sr * 0.5) * (p.bad_weather_mult if self.bad else 1.0)
        if self.year == self.cfg.force_failure_year:
            W = W * 0.5
        self.fail_prev = self.bad
        self.W_reg = W
        n = self.H.cap
        self.W_hh = W * np.exp(sl * rng.standard_normal(n) - sl * sl * 0.5)
        self.W_lord = W * np.ones(max(self.n_lords, 1))

    def _plague_draw(self):
        if not self.cfg.plague:
            return 0.0
        p, rng = self.p, self.rng["plague"]
        if self.ysp >= 0:
            self.ysp += 1
            if self.ysp > p.plague_span:      # postplague-basics: the plague era ends
                return 0.0
        # postplague-basics: one pandemic per run (the Black Death); afterwards only recurrences
        if self.ysp < 0 and rng.random() < p.pandemic_hazard:
            lo, hi = self.lo_hi("pandemic_mort")
            self.ysp = 0
            m = rng.uniform(lo, hi)
            self.events.append((self.year, "pandemic", m))
            return m
        span = p.plague_quiet_after
        if self.ysp < 0:
            return 0.0
        if self.ysp < span:
            hz = p.recur_hazard + (p.quiet_hazard - p.recur_hazard) * (self.ysp / span)
            med, (lo, hi) = p.recur_mort, self.lo_hi("recur_mort")
        else:
            hz = p.quiet_hazard
            med, (lo, hi) = p.quiet_mort, self.lo_hi("quiet_mort")
        if rng.random() < hz:
            s = np.log(hi / lo) / (2 * CONST["z90"])
            m = float(min(med * np.exp(s * rng.standard_normal()), hi))
            self.events.append((self.year, "plague", m))
            return m
        return 0.0

    # ------------------------------------------------------------------ the year
    RECORD_KEYS = ("year", "pop", "hh", "landless_share", "mkt_land", "wage_share", "pg_nom", "pc_nom",
                   "wage_nom", "wage_real", "rent_acre", "rent_wage", "output_pc", "N_mean", "oxen", "sheep",
                   "kappa_mean", "comp_share", "W", "plague", "P_level", "yield_acre", "dues_share",
                   "holdings_lt_hstar", "holdings_ge_18", "colonised", "subdivided", "S_v", "F_mean",
                   "flights", "bindings", "withholds", "conversions", "exits", "leases_comp", "sown_area",
                   "missed", "labour_used_share", "byemp_days", "celibacy", "hh_size", "harvest", "stocks_pre",
                   "pg_post", "mkt_land_nd", "wage_share_nd", "dues_real_acre", "binding_serf", "wage_income_landless", "yield_seed",
                   "marr_age", "niche_avail", "celib_share", "wage_basket", "tithe_share", "tax_share", "ale_pc", "servant_share", "servant_f_share",
                   "pop_town", "mig_to_town", "mig_from_town", "town_income_gap",
                   "spoil_share", "export_share", "import_share", "arable_share", "dairy_share")

    def run(self, years=None):
        years = years or self.cfg.years
        for _ in range(years):
            self.step()
            if not self.viable_now():
                break
        return self

    def viable_now(self):
        return self.rec["pop"][-1] > self.p.viability_floor * self.pop0 * CONST["abort_floor"]

    def step(self):
        H, p = self.H, self.p
        H.ensure(H.n * 2 + CONST["per_100"])
        self.L.physical.open(self._stocks())
        self._weather()
        self._annual_aggregates()
        self.counters = dict(flights=0, bindings=0, withholds=0, conversions=0, exits=0, colonised=0,
                             subdivided=0)
        n = H.cap
        self.consumed = np.zeros(n)
        self.need_year = np.zeros(n)
        self.own_days = np.zeros(n)
        self.hired_in = np.zeros(n)
        self.hired_out = np.zeros(n)
        self.services_out = np.zeros(n)
        self.harvest = np.zeros(n)
        self.wage_bill_hh = np.zeros(n)
        self.wage_due = np.zeros(n)
        self.wage_bill_l = np.zeros(max(self.n_lords, 1))
        self.lab_stats, self.trade_stats = [], []
        self._expected_harvest()
        self.late = {k: np.zeros(n) for k in "wsh"}
        self.missed = {k: np.zeros(n) for k in "wsh"}
        self.avail_days = np.zeros(n)
        self.byemp = np.zeros(n)
        self.Lr.hired_days[:] = 0.0
        self.Lr.service_days[:] = 0.0
        if self.year > 0 or self.Lr.wage_last is not None:
            self.Lr.wage_last = self.Lr.wage_paid.copy()
        self.Lr.wage_paid[:] = 0.0
        self.loans_year = self.repaid_year = 0.0
        if not hasattr(self, "credit_DS"):
            self.credit_DS = [0.0, 0.0]
        self.Lr.harvest = np.zeros(max(self.n_lords, 1))
        self.dlate = {k: np.zeros(max(self.n_lords, 1)) for k in "wsh"}
        self.dmissed = {k: np.zeros(max(self.n_lords, 1)) for k in "wsh"}
        self.flow = dict(harvest=0.0, seed=0.0, consumed=0.0, spoiled=0.0, fodder=0.0, lord_use=0.0,
                         culled=0.0, cloth_made=0.0, cloth_used=0.0, escheat=0.0, grain_in=0.0, grain_out=0.0,
                         cloth_in=0.0, cloth_out=0.0, tax=0.0, ale=0.0)
        for q in QUARTER_ORDER:
            self.quarter = q
            self._quarter(q)
        self._annual()
        self.year += 1

    # ------------------------------------------------------------------ quarter
    def _quarter(self, q):
        H, p = self.H, self.p
        alive = np.flatnonzero(H.alive[:H.n])
        self.alive_idx = alive
        if q in (Q4, Q2, Q3):
            self._peak_work(q, alive)
        else:
            self._slack_work(q, alive)
        town.produce(self)
        if q == Q3:
            self.sessions_left = 1
            mkt.goods_session(self, alive)
            self.stocks_pre = float(self.H.grain[alive].sum() + self.Lr.grain.sum())
            self._harvest(alive)
            church.collect(self, alive)
            mkt.settle_harvest_wages(self, alive)
            if self.lords_on:
                inst.settle_obligations(self, alive)
        if q == Q4:
            self._sow(alive)
        self.sessions_left = SESSIONS_LEFT[q]
        mkt.goods_session(self, alive)
        if self.cfg.credit:
            credit.session(self, alive)
        if q == Q3:
            self.pg_post = self.pg
        church.alms(self, alive, self.p.basket_grain * self._ae(alive) / Q)
        self._consume(alive)
        town.consume(self)
        town.export_surplus(self)
        if self.lords_on:
            inst.enforcement_quarter(self)
        self._price_level_quarter()

    def real_wage(self):
        """Real day wage in units of the base consumption basket (real-wage metric): the nominal wage
        w·pg·P deflated by the price of the t = 0 basket, P·(w_g·pg + w_c·pc), with w_g = 1 − s and w_c = s/pc0 the
        base expenditure weights of grain and the composite. Unlike the grain wage it does not rise merely because
        grain is cheap. Prices are renormalised so the base index is 1 in each session, so this is ≈ w·pg."""
        cpi = self.wg_weight * self.pg + self.wc_weight * self.pc
        return float(self.wage * self.pg / max(cpi, EPS))

    def _price_level_quarter(self):
        p, rng = self.p, self.rng["market"]
        mu = p.pi_mu_high if self.pi_regime else p.pi_mu_quiet
        switch = 1.0 / (p.pi_regime_years * Q)
        if rng.random() < switch:
            self.pi_regime = 1 - self.pi_regime
        self.P_level *= np.exp((mu + p.pi_sd * rng.standard_normal()) / Q)

    def _sow(self, alive):
        """Seed for the year's crops is set aside when winter corn is sown (spring seed is held back)."""
        H = self.H
        s = np.minimum(H.grain[alive], self.seed_need[alive])
        self.seed_short = np.ones(H.cap)
        self.seed_short[alive] = np.where(self.seed_need[alive] > 0, s / np.maximum(self.seed_need[alive], EPS), 1.0)
        H.grain[alive] -= s
        self.flow["seed"] += s.sum()
        if self.lords_on:
            need = (self.D_win + self.D_spr) * self.p.seed_per_acre
            s2 = np.minimum(self.Lr.grain, need)
            self.Lr.grain -= s2
            self.flow["seed"] += s2.sum()
            self.D_seed_short = np.where(need > 0, s2 / np.maximum(need, EPS), 1.0)

    def _rest_days(self, A_crop):
        """Field work beyond the core operations (harrowing, weeding, carting): total_days_acre less the core
        tasks. A quarter of it falls in the slack season; the rest is spread over the three peak quarters."""
        p = self.p
        core = (1.0 / p.plough_acres_day + 1.0 / p.sow_acres_day + 1.0 / p.reap_acres_day
                + (p.Y_max_q2 * p.peasant_yield_ratio * 0.5) / p.thresh_bu_day)
        return max(p.total_days_acre - core, 0.0) * A_crop

    def _task(self, q, A_win, A_spr, A_fal, A_crop, oxen):
        """(team-days of ploughing, core person-days, rest person-days, other person-days) for quarter q.
        Core work undone loses its crop; rest work undone loses π_w of it; other work (fallow ploughing,
        tending) does not enter the yield."""
        p = self.p
        npk = len((Q4, Q2, Q3))
        rest = self._rest_days(A_crop) * (1.0 - 1.0 / Q) / npk
        tend = oxen * p.tending_days * CONST["days_per_year"] / Q
        if q == Q4:
            team = A_win / p.plough_acres_day
            core = team + A_win / p.sow_acres_day
            other = tend
        elif q == Q2:
            team = A_spr / p.plough_acres_day
            core = team + A_spr / p.sow_acres_day
            other = tend + p.fallow_passes * A_fal / p.plough_acres_day
        else:
            team = np.zeros_like(A_crop)
            core = A_crop / p.reap_acres_day
            other = tend
        return team, core, rest, other

    def _peak_work(self, q, alive):
        """Two sub-windows. Core work not done in sub-window 1 is late; not done in 2 is undone (§1.1).
        Ploughing needs oxen as well as hands. Labour goes to core work, then the rest, then other work."""
        H, p = self.H, self.p
        nl = max(self.n_lords, 1)
        team, core, rest, other = self._task(q, self.A_win[alive], self.A_spr[alive], self.A_fal[alive],
                                             self.A_win[alive] + self.A_spr[alive], H.oxen[alive])
        dteam, dcore, drest, dother = self._task(q, self.D_win, self.D_spr, self.D_fal, self.D_win + self.D_spr,
                                                 self.Lr.oxen)
        cap_w = self._workers(alive) * p.days_per_subwindow
        per_sw = p.team_days_year / (SW * CONST["plough_quarters"]) / p.oxen_per_team
        oxen = H.oxen[alive] if self.cfg.herd_feed_link else self.ox_target[alive]
        ox_tday, dox = oxen * per_sw, self.Lr.oxen * per_sw
        # pooled plough teams (SRC-A §5): ox-days an owner does not need go to neighbours on the same estate
        est = H.lord[alive]
        nl_ = max(self.n_lords, 1)
        surplus = np.maximum(ox_tday - team, 0.0)
        lack = np.maximum(team - ox_tday, 0.0)
        S_e = np.bincount(est, surplus, nl_)
        D_e = np.bincount(est, lack, nl_)
        fill = np.where(D_e > 0, np.minimum(1.0, S_e / np.maximum(D_e, EPS)), 0.0)
        ox_tday = np.minimum(ox_tday, team) + lack * fill[est] + np.maximum(ox_tday - team, 0.0) * (1.0 - np.where(S_e > 0, np.minimum(1.0, D_e / np.maximum(S_e, EPS)), 0.0)[est])
        services = inst.services_due(self, alive, q) if self.lords_on else np.zeros(alive.size)
        coerced = H.rule[alive] == RULE_COERCED
        compl = inst.compliance(self, alive) if self.lords_on else np.ones(alive.size)
        hl = H.lord[alive]
        share = {Q4: self.A_win, Q2: self.A_spr}.get(q)
        dshare = {Q4: self.D_win, Q2: self.D_spr}.get(q)
        crop_all = np.maximum(self.A_win + self.A_spr, EPS)
        exp_y = self.expected_harvest_hh[alive] * (share[alive] / crop_all[alive] if share is not None else 1.0)
        dcrop = np.maximum(self.D_win + self.D_spr, EPS)
        dexp = self.expected_harvest_l * (dshare / dcrop if dshare is not None else 1.0)
        # a core day saves its share of the crop; a rest day saves π_w of it
        mv_core, mv_rest = exp_y / np.maximum(core, EPS), p.pi_w * exp_y / np.maximum(rest, EPS)
        dmv_core, dmv_rest = dexp / np.maximum(dcore, EPS), p.pi_w * dexp / np.maximum(drest, EPS)
        rc, rr, ro = core.copy(), rest.copy(), other.copy()
        drc, drr, dro = dcore.copy(), drest.copy(), dother.copy()
        trem, dtrem = team.copy(), dteam.copy()
        done_core = []
        ddone_core = []
        svc_left = services.copy()

        def ox_ok(r, tr, ox):
            return np.maximum(r - np.maximum(tr - ox, 0.0), 0.0)

        for s in range(SW):
            cap = cap_w.copy()
            svc_first = np.where(coerced, np.minimum(svc_left, cap), 0.0) if s == 0 else np.zeros(alive.size)
            cap -= svc_first
            can = ox_ok(rc, trem, ox_tday)
            own_c = np.minimum(can, cap)
            cap -= own_c
            own_r = np.minimum(rr, cap)
            cap -= own_r
            svc_after = np.where(~coerced, np.minimum(svc_left - svc_first, cap), 0.0)
            cap -= svc_after
            svc_d = svc_first + svc_after
            svc_left -= svc_d
            oth = np.minimum(ro, cap)
            cap -= oth
            ro -= oth
            def_c, def_r = np.maximum(can - own_c, 0.0), np.maximum(rr - own_r, 0.0)
            mv = np.where(def_c > 0, mv_core, mv_rest)
            svc_by_lord = np.bincount(hl, svc_d * compl, nl) if self.lords_on else np.zeros(nl)
            dcan = ox_ok(drc, dtrem, dox)
            ds_c = np.minimum(svc_by_lord, dcan)
            ds_r = np.minimum(svc_by_lord - ds_c, drr)
            ddef_c, ddef_r = np.maximum(dcan - ds_c, 0.0), np.maximum(drr - ds_r, 0.0)
            dmv = np.where(ddef_c > 0, dmv_core, dmv_rest)
            hired_hh, hired_l, supplied = mkt.labour_session(self, alive, def_c + def_r, ddef_c + ddef_r + dro,
                                                             cap, q, mv, dmv)
            hc = np.minimum(hired_hh, def_c)
            hr = hired_hh - hc
            dhc = np.minimum(hired_l, ddef_c)
            dhr = np.minimum(hired_l - dhc, ddef_r)
            dro = np.maximum(dro - (hired_l - dhc - dhr), 0.0)
            got_c, dgot_c = own_c + hc, ds_c + dhc
            done_core.append(np.minimum(got_c, rc))
            ddone_core.append(np.minimum(dgot_c, drc))
            tsh = np.where(rc > 0, np.minimum(1.0, got_c / np.maximum(rc, EPS)), 0.0)
            dtsh = np.where(drc > 0, np.minimum(1.0, dgot_c / np.maximum(drc, EPS)), 0.0)
            trem, dtrem = trem * (1.0 - tsh), dtrem * (1.0 - dtsh)
            rc, drc = rc - done_core[-1], drc - ddone_core[-1]
            rr = np.maximum(rr - own_r - hr, 0.0)
            drr = np.maximum(drr - ds_r - dhr, 0.0)
            self.own_days[alive] += own_c + own_r + svc_d + oth
            self.services_out[alive] += svc_d
            self.hired_in[alive] += hired_hh
            self.hired_out[alive] += supplied
            self.avail_days[alive] += cap_w
            self.Lr.hired_days += hired_l
            self.Lr.service_days += ds_c + ds_r
        key = {Q4: "w", Q2: "s", Q3: "h"}[q]
        tot, dtot = np.maximum(core, EPS), np.maximum(dcore, EPS)
        rtot, drtot = np.maximum(rest, EPS), np.maximum(drest, EPS)
        self.late[key][alive] = np.where(core > 0, done_core[1] / tot, 0.0) + np.where(rest > 0, rr / rtot, 0.0)
        self.missed[key][alive] = np.where(core > 0, rc / tot, 0.0)
        self.dlate[key] = np.where(dcore > 0, ddone_core[1] / dtot, 0.0) + np.where(drest > 0, drr / drtot, 0.0)
        self.dmissed[key] = np.where(dcore > 0, drc / dtot, 0.0)
        if self.lords_on:
            inst.services_shortfall(self, alive, svc_left)

    def _slack_work(self, q, alive):
        """Threshing (half of last harvest each slack quarter) and cloth from wool, with hired help."""
        H, p = self.H, self.p
        cap = self._workers(alive) * p.days_slack_quarter
        last = getattr(self, "last_harvest", np.zeros(H.cap))[alive]
        thresh = last * 0.5 / p.thresh_bu_day
        if q == Q1:
            thresh = thresh + self._rest_days(self.A_win[alive] + self.A_spr[alive]) / Q
        # audit-fixes (#11): byemp_days is Clark's observed household by-employment (two adult workers), applied
        # per worker; a household short of food works its whole slack capacity (work rises with unmet need)
        # D-10: herding takes slack-season days in proportion to the flock
        free = np.maximum(cap - thresh - H.sheep[alive] * p.herd_days_sheep - self.A_pas[alive] * p.dairy_days_acre,
                          0.0)                                   # D-17: dairy work too
        # D-18: the year's ale must be brewed: a household brews with its own slack time first and hires brewers
        # (alewives) for the rest
        brew = mkt.ale_want(self, alive) * p.brew_days_bu
        own_brew = np.minimum(brew, free)
        free = free - own_brew
        brew_hire = brew - own_brew
        # D-20: holdings need upkeep in the slack season (hedging, ditching, fencing, carting): own time first,
        # hired labour for the rest; what is left undone costs next year's crop
        maint = self.held_area[alive] * p.maint_days_acre
        own_m = np.minimum(maint, free)
        free = free - own_m
        maint_hire = maint - own_m
        self.flow["brew_days"] = float(brew.sum())
        needy = H.grain[alive] < mkt.food_target(self, alive)
        cap_after = np.where(needy, free, np.minimum(free, p.byemp_days * self._workers(alive) / 2))
        # lords' wool is worked by hired slack labour first, at the slack wage
        lab_w = p.second_good_labour * (1.0 - p.wool_saving)
        wool_days = self.Lr.wool / p.wool_per_cloth * lab_w
        # audit-fixes (#8): lords' outlays on enforcement, retinues, clearing, improvement and buying in are paid
        # as wages for service days, so extraction returns to households instead of leaving the economy
        w_s = max(mkt.slack_wage(self), EPS)
        serv_days = self.Lr.outlay / w_s if self.lords_on else np.zeros_like(wool_days)
        dmaint = self.D_ara * p.maint_days_acre if self.lords_on else np.zeros_like(wool_days)
        hired_hh, hired_l, supplied = mkt.labour_session(self, alive, brew_hire + maint_hire,
                                                         wool_days + serv_days + dmaint, cap_after, q)
        self.own_days[alive] += own_brew + own_m
        self.hired_in[alive] += hired_hh
        # maintenance done: own plus the hired days beyond brewing (brewing is hired first)
        m_hired = np.maximum(hired_hh - brew_hire, 0.0)
        self.maint_undone = np.zeros(H.cap)
        self.maint_undone[alive] = np.where(maint > 0, np.maximum(maint - own_m - m_hired, 0.0)
                                            / np.maximum(maint, EPS), 0.0)
        wool_hired = np.minimum(hired_l, wool_days)
        # what could not be hired lapses: there were not the hands to spend it on (D-17), so the grain returns
        # to the lord's spendable surplus instead of sitting in reserve
        self.Lr.outlay[:] = 0.0
        lmade = wool_hired / lab_w
        self.Lr.wool = np.maximum(self.Lr.wool - lmade * p.wool_per_cloth, 0.0)
        self.Lr.cloth += lmade
        own = np.maximum(cap_after - supplied, 0.0)
        # D-1: the composite can be made from labour alone; own wool, when there is any, saves labour
        units_w = np.clip(np.minimum(H.wool[alive] / p.wool_per_cloth, own / lab_w), 0.0, None)
        units_l = (own - units_w * lab_w) / p.second_good_labour
        made = units_w + units_l
        H.wool[alive] = np.maximum(H.wool[alive] - units_w * p.wool_per_cloth, 0.0)
        H.cloth[alive] += made
        own_cloth = own
        self.flow["cloth_made"] += made.sum() + lmade.sum()
        self.own_days[alive] += thresh + own_cloth
        self.byemp[alive] += own_cloth + supplied
        self.hired_out[alive] += supplied
        self.avail_days[alive] += cap

    def _expected_harvest(self):
        """Crop expected at the start of the year (for harvest-wage budgets and bids)."""
        P, p, H = self.P, self.p, self.H
        crop = (self.rot == 1) | (self.rot == 2)
        ymax = np.array([p.Y_max_q1, p.Y_max_q2, p.Y_max_q3])[P.quality]
        base = ymax * self.ysat(P.N) * P.area * crop
        hold = P.holder >= 0
        hi = np.where(hold, P.holder, 0)
        self.expected_harvest_hh = np.bincount(hi, base * hold * p.peasant_yield_ratio, H.cap)
        self.expected_harvest_l = np.bincount(P.estate, base * (P.status == ST_DEMESNE), max(self.n_lords, 1))

    def _harvest(self, alive):
        H, P, p = self.H, self.P, self.p
        crop = (self.rot == 1) | (self.rot == 2)
        hold = (P.holder >= 0) & crop
        dem = (P.status == ST_DEMESNE) & crop
        ymax = np.array([p.Y_max_q1, p.Y_max_q2, p.Y_max_q3])[P.quality]
        base = ymax * self.ysat(P.N) * P.area
        hi = np.where(hold, P.holder, 0)
        # late work (second sub-window) loses π_w of the crop; work never done loses that share of the crop
        lw = np.minimum(1.0, self.missed["w"] + p.pi_w * self.late["w"])
        ls = np.minimum(1.0, self.missed["s"] + p.pi_w * self.late["s"])
        loss_h = np.minimum(1.0, self.missed["h"] + p.pi_w * self.late["h"])
        win = self.rot == 1
        loss_s = np.where(win, lw[hi], ls[hi])
        seedf = getattr(self, "seed_short", np.ones(H.cap))
        und = getattr(self, "maint_undone", np.zeros(H.cap))
        und = und if und.size == H.cap else np.zeros(H.cap)
        y_h = base * p.peasant_yield_ratio * self.W_hh[hi] * (1.0 - loss_s) * (1.0 - loss_h[hi]) * seedf[hi] \
            * (1.0 - p.maint_loss * und[hi])
        y_h = np.where(hold, np.maximum(y_h, 0.0), 0.0)
        e = P.estate
        dlw = np.minimum(1.0, self.dmissed["w"] + p.pi_w * self.dlate["w"])
        dls = np.minimum(1.0, self.dmissed["s"] + p.pi_w * self.dlate["s"])
        dl_h = np.minimum(1.0, self.dmissed["h"] + p.pi_w * self.dlate["h"])
        dl_s = np.where(win, dlw[e], dls[e])
        dseed = getattr(self, "D_seed_short", np.ones(max(self.n_lords, 1)))
        y_d = np.where(dem, base * self.W_lord[e] * (1.0 - dl_s) * (1.0 - dl_h[e]) * dseed[e], 0.0)
        self.plot_yield = y_h + y_d
        hv = np.bincount(hi, y_h, H.cap)
        H.grain += hv
        self.harvest = hv
        self.last_harvest = hv
        lv = np.bincount(e, y_d, max(self.n_lords, 1))
        self.Lr.grain += lv
        self.Lr.harvest = lv
        self.flow["harvest"] += hv.sum() + lv.sum()

    def _consume(self, alive):
        H, p = self.H, self.p
        need = p.basket_grain * self._ae(alive) / Q
        # seed corn is protected after the harvest until it is sown in Q4
        protect = self.seed_need[alive] if self.quarter == Q3 else 0.0
        eat = np.clip(H.grain[alive] - protect, 0.0, need)
        H.grain[alive] -= eat
        short = need - eat
        self.flow["consumed"] += eat.sum()
        self.consumed[alive] += need - short
        self.need_year[alive] += need
        cw = mkt.cloth_want(self, alive) / Q
        use = np.minimum(H.cloth[alive], cw)

        H.cloth[alive] -= use
        self.flow["cloth_used"] += use.sum()
        # D-11: drink and fattening out of grain above the food target, as income allows
        tgt = mkt.food_target(self, alive)
        ale = np.minimum(mkt.ale_want(self, alive) / Q, np.maximum(H.grain[alive] - tgt, 0.0))
        H.grain[alive] -= ale
        self.flow["ale"] += ale.sum()
        left = np.maximum(mkt.discretionary(self, alive) - mkt.ale_want(self, alive), 0.0) / Q
        room = np.maximum(H.grain[alive] - mkt.reserve(self, alive), 0.0)
        feed = np.minimum(np.minimum(room, left), p.fatten_bu * H.oxen[alive] / Q)
        meat = feed * p.feed_conv
        H.grain[alive] += meat - feed
        self.flow["fodder"] += feed.sum()
        self.flow["culled"] += meat.sum()
        sp = H.grain[alive] * p.spoilage / Q
        H.grain[alive] -= sp
        self.flow["spoiled"] += sp.sum()
        if self.lords_on:
            lneed = p.basket_grain * p.lord_maint / Q
            le = np.minimum(self.Lr.grain, lneed)
            self.Lr.grain -= le
            lsp = self.Lr.grain * p.spoilage / Q
            if self.cfg.stocks_unlimited:
                lsp = lsp * 0.0
            self.Lr.grain -= lsp
            self.flow["lord_use"] += le.sum()
            self.flow["spoiled"] += lsp.sum()
            lcu = self.Lr.cloth.copy() if self.cfg.lord_spend else np.minimum(self.Lr.cloth, mkt.lord_cloth_want(self) / Q)
            self.Lr.cloth -= lcu
            self.flow["cloth_used"] += lcu.sum()

    # ------------------------------------------------------------------ annual (Michaelmas)
    def _annual(self):
        H, p = self.H, self.p
        alive = np.flatnonzero(H.alive[:H.n])
        net = np.maximum(self.harvest[alive] - self.seed_need[alive], 0.0)
        H.income[alive] = np.where(self.own_days[alive] > 0, net / np.maximum(self.own_days[alive], EPS), 0.0)
        # audit-fixes (#3): peak-season employment rate, the chance a day offered for hire finds work
        pk = [(V, S) for (q, V, S, w) in self.lab_stats if q in (Q4, Q2, Q3)]
        S_tot = sum(S for _, S in pk)
        self.emp_rate = float(sum(min(V, S) for V, S in pk) / S_tot) if S_tot > 0 else 0.0
        H.ywage[alive] = self.hired_out[alive] * self.wage
        H.yinc[alive] = np.maximum(self.harvest[alive] - self.seed_need[alive], 0.0) + H.ywage[alive]
        H.cover[alive] = np.where(self.need_year[alive] > 0,
                                  self.consumed[alive] / np.maximum(self.need_year[alive], EPS), 1.0)
        H.hungry_years[alive] = np.where(H.cover[alive] < p.theta_h, H.hungry_years[alive] + 1, 0)
        self._soil()
        if self.cfg.land_use_live:
            land_use.convert(self)
        self._herd(alive)
        taxation.annual(self, alive)
        if self.cfg.open_economy:
            external.sell_wool(self, alive)
            external.annual(self)
        if self.cfg.credit:
            credit.annual(self, alive)
        service.hire(self, alive)
        self._demography(alive)
        live = np.flatnonzero(H.alive[:H.n])          # servants who married or died leave service
        H.serv[live] = np.minimum(H.serv[live], H.cands[live])
        hosted = float(H.serv_in[live].sum())
        H.serv_in[live] *= float(H.serv[live].sum()) / hosted if hosted > 0 else 0.0
        town.demography(self)
        town.migrate(self, live)
        H.serv_f[live] = np.minimum(np.minimum(H.serv_f[live], H.cands_f[live]), H.serv[live])
        if self.lords_on:
            inst.annual(self)
        else:
            inst.allocate_vacant_customary(self)
        self._recategorise()
        closing = self._pop_by_cat()
        self.L.population_closing = closing
        inst.update_kappa(self)
        self._record()
        self._check_ledgers(closing)
        self.L.population.open(closing)
        if self.year > 0 and self.year % int(p.compact_every) == 0:
            self._compact()

    def _soil(self):
        if self.cfg.soil_frozen:
            return
        P, p, H = self.P, self.p, self.H
        fal = self.rot == 0
        spr = self.rot == 2
        ara = P.use == USE_ARABLE
        hold = P.holder >= 0
        hi = np.where(hold, P.holder, 0)
        # manure N: household herd spread over its arable, scaled by the household's manure effort
        effort = inst.manure_effort(self)
        manN = (H.oxen * p.manure_N_ox + H.sheep * p.manure_N_sheep) * effort
        per_ha = np.where(self.A_ara > 0, manN / np.maximum(self.A_ara * H2A, EPS), 0.0)
        lman = (self.Lr.oxen * p.manure_N_ox + self.Lr.sheep * p.manure_N_sheep)
        lper = np.where(self.D_ara > 0, lman / np.maximum(self.D_ara * H2A, EPS), 0.0)
        man = np.where(hold & ara, per_ha[hi], 0.0) + np.where((P.status == ST_DEMESNE) & ara, lper[P.estate], 0.0)
        yha = self.plot_yield / np.maximum(P.area, EPS) * A2H
        dN = (p.b_N + p.a_f * fal + p.a_l * p.legume_share_spring * spr + man
              - p.h_offtake * yha - (p.leach + p.erosion) * P.N)
        dN = np.where(P.use == USE_WASTE, p.b_N - (p.leach + p.erosion) * P.N, dN)
        P.N[:] = np.maximum(P.N + dN, 0.0)

    def _herd(self, alive):
        H, p = self.H, self.p
        self._annual_aggregates()
        # fodder grain for draught animals (scaled by work done), shortfalls culled
        work_share = np.minimum(1.0, self.own_days[alive] / np.maximum(self.avail_days[alive], EPS))
        fod = H.oxen[alive] * p.horse_share * p.oats_per_horse / p.horse_ox_equiv * (p.m0_idle + (1.0 - p.m0_idle) * work_share)
        paid = np.minimum(H.grain[alive], fod)
        H.grain[alive] -= paid
        self.flow["fodder"] += paid.sum()
        fed = np.where(fod > 0, paid / np.maximum(fod, EPS), 1.0)
        H.oxen[alive] *= 1.0 - p.horse_share * (1.0 - fed)    # only horses depend on grain fodder
        hungry = H.cover[alive] < p.theta_h
        # B6h: hungry households cull a share of the herd (sheep, then oxen) in proportion to the shortfall
        cull = np.where(hungry, (p.theta_h - H.cover[alive]) / p.theta_h, 0.0)
        severe = p.theta_h * 0.5
        cull_ox = np.where(H.cover[alive] < severe, (severe - H.cover[alive]) / severe, 0.0)
        dsh, dox = H.sheep[alive] * cull, H.oxen[alive] * cull_ox
        food = dsh * p.sheep_food_bu + dox * p.ox_food_bu
        H.sheep[alive] -= dsh
        H.oxen[alive] -= dox
        H.grain[alive] += food
        self.flow["culled"] += food.sum()
        tgt = self.ox_target[alive]
        # audit-fixes (#15): herds grow toward the target only by breeding (herd_growth is a natural-increase rate,
        # halved while hungry); animals above the target (less land or pasture) are slaughtered and eaten, not
        # lost
        rate = np.where(hungry, 0.5, 1.0)
        ox, sh = H.oxen[alive], H.sheep[alive]
        scap = self.sheep_cap[alive]
        up_ox = np.where(tgt > ox, p.herd_growth_cattle * rate * (tgt - ox), 0.0)
        up_sh = np.where(scap > sh, p.herd_growth_sheep * rate * (scap - sh), 0.0)
        down_ox = np.where(ox > tgt, p.herd_growth_cattle * (ox - tgt), 0.0)
        down_sh = np.where(sh > scap, p.herd_growth_sheep * (sh - scap), 0.0)
        H.oxen[alive] = ox + up_ox - down_ox
        H.sheep[alive] = sh + up_sh - down_sh
        meat = down_ox * p.ox_food_bu + down_sh * p.sheep_food_bu
        H.grain[alive] += meat
        self.flow["culled"] += meat.sum()
        H.wool[alive] += H.sheep[alive] * p.wool_per_sheep
        # D-17: dairy produce from pasture (milk, butter, cheese), eaten as food
        dairy = p.dairy_bu_acre * self.A_pas[alive]
        H.grain[alive] += dairy
        self.flow["dairy"] = self.flow.get("dairy", 0.0) + float(dairy.sum())
        if self.lords_on:
            dtgt = self.D_ara * p.oxen_per_team / p.acres_per_team
            stgt = np.maximum(self.D_pas - dtgt * p.pasture_per_ox, 0.0) * p.sheep_per_acre
            # audit-fixes (#15): demesne herds also breed toward the target and slaughter the excess
            if not getattr(self, "_lherd_init", False):     # demesne herds start at their targets
                self.Lr.oxen, self.Lr.sheep, self._lherd_init = dtgt.copy(), stgt.copy(), True
            lo, ls = self.Lr.oxen, self.Lr.sheep
            d_o = np.where(dtgt > lo, p.herd_growth_cattle * (dtgt - lo), -p.herd_growth_cattle * (lo - dtgt))
            d_s = np.where(stgt > ls, p.herd_growth_sheep * (stgt - ls), -p.herd_growth_sheep * (ls - stgt))
            lmeat = np.maximum(-d_o, 0.0) * p.ox_food_bu + np.maximum(-d_s, 0.0) * p.sheep_food_bu
            self.Lr.oxen = lo + d_o
            self.Lr.sheep = ls + d_s
            self.Lr.grain += lmeat
            self.flow["culled"] += lmeat.sum()
            self.Lr.wool += self.Lr.sheep * p.wool_per_sheep
            ld = p.dairy_bu_acre * self.D_pas
            self.Lr.grain += ld
            self.flow["dairy"] = self.flow.get("dairy", 0.0) + float(ld.sum())
            lf = self.Lr.oxen * p.horse_share * p.oats_per_horse / p.horse_ox_equiv
            lp = np.minimum(self.Lr.grain, lf)
            self.Lr.grain -= lp
            self.flow["fodder"] += lp.sum()

    # ------------------------------------------------------------------ demography (core)
    def _demography(self, alive):
        H, p, rng = self.H, self.p, self.rng["demography"]
        y = self.year
        births = deaths = 0
        bc = np.zeros(len(POP_CATEGORIES))
        dc = np.zeros(len(POP_CATEGORIES))
        cat = H.cat[alive]
        # births to fecund couples
        fert = p.tfr_marital_peasant / (p.fecund_end_age - p.marr_age_peasant)
        fecund = (H.adults[alive] == 2) & (H.fec_until[alive] > y)
        b = rng.poisson(fert * fecund)
        inf_d = rng.binomial(b, p.infant_mort)
        H.children[alive] += b - inf_d
        np.add.at(bc, cat, b)
        np.add.at(dc, cat, inf_d)
        # mortality: background, famine, plague
        # two adult hazards (core has no ages): fecund-age adults so that marriage_broken of marriages end
        # by death before fecundity ends (Levine's statistic, for marriages at his age 26); older adults so that
        # life expectancy at 25 equals e25
        F = p.fecund_end_age - p.marr_age_peasant
        h_y = -np.log(1.0 - p.marriage_broken) / (2 * F)
        # audit-fixes (#7): survival to age 25 is a life-table fact, not tied to the marriage age: children face
        # m_child until they become candidates (cand_entry_age), candidates h_y from then to 25
        A = CONST["life_table_age"]
        m_child = 1.0 - (p.survival_25 / (1.0 - p.infant_mort) / np.exp(-h_y * (A - p.cand_entry_age))) \
            ** (1.0 / p.cand_entry_age)
        span = p.fecund_end_age - A
        s_y = np.exp(-h_y * span)
        h_o = s_y / max(p.e25 - (1.0 - s_y) / h_y, EPS)
        old = H.fec_until[alive] <= y
        fam = p.famine_slope * np.maximum(0.0, 1.0 - H.cover[alive])
        plague = self._plague_draw()
        self.plague_m = plague
        # diagnostic: deaths attributed to causes in proportion to their hazards
        self.dstats = dict(births=float(b.sum()), infant=float(inf_d.sum()), base=0.0, famine=0.0, plague=0.0)

        def kill(arr, base):
            pr = 1.0 - (1.0 - base) * (1.0 - fam) * (1.0 - plague)
            k = rng.binomial(arr[alive], np.clip(pr, 0.0, 1.0))
            arr[alive] -= k
            np.add.at(dc, cat, k)
            tot = np.maximum(base + fam + plague, EPS)
            self.dstats["base"] += float((k * base / tot).sum())
            self.dstats["famine"] += float((k * fam / tot).sum())
            self.dstats["plague"] += float((k * plague / tot).sum())
            return k

        kill(H.children, m_child)
        c_before = H.cands[alive].copy()
        dead_c = kill(H.cands, h_y)
        # D-12: dead candidates' sexes, and any who were in service
        H.cands[alive] = c_before
        inst.take_cands(self, alive, dead_c)
        H.serv[alive] = np.minimum(H.serv[alive], H.cands[alive])
        H.serv_f[alive] = np.minimum(H.serv_f[alive], H.cands_f[alive])
        kill(H.celibs, np.where(old, h_o, h_y))
        kill(H.adults, np.where(old, h_o, h_y))
        # children come of age
        up = rng.binomial(H.children[alive], 1.0 / p.cand_entry_age)
        H.children[alive] -= up
        H.cands[alive] += up
        H.cands_f[alive] += rng.binomial(up, CONST["female_share"])
        self.births_by_cat, self.deaths_by_cat = bc, dc
        # household formation: niche channel (holders), wage channel (anyone), celibacy
        inst.formation(self, alive)
        if self.cfg.migration_valve:
            inst.migration(self)
        inst.remarriage(self)
        # succession and extinction
        inst.succession(self)

    # ------------------------------------------------------------------ categories, ledgers, records
    def _recategorise(self):
        H, P = self.H, self.P
        n = H.cap
        hold = P.holder >= 0
        hi = np.where(hold, P.holder, 0)
        a = P.area * hold
        lease = np.bincount(hi, a * ((P.status == ST_LEASE_COMP) | (P.status == ST_LEASE_NEG)), n)
        serf = np.bincount(hi, a * (P.status == ST_SERF), n)
        cust = np.bincount(hi, a * (P.status == ST_CUSTOMARY), n)
        free = np.bincount(hi, a * (P.status == ST_FREE), n)
        stack = np.vstack([serf, cust, free, lease])
        top = stack.argmax(axis=0)
        has = stack.sum(axis=0) > 0
        cat_of = np.array([CAT_SERF, CAT_CUSTOMARY, CAT_FREE, CAT_LEASE])
        newcat = np.where(has, cat_of[top], CAT_LANDLESS)
        live = np.flatnonzero(H.alive[:H.n])
        changed = live[H.cat[live] != newcat[live]]
        pers = (H.adults + H.children + H.cands + H.celibs)
        for c_from, c_to, k in zip(H.cat[changed], newcat[changed], pers[changed]):
            self.L.population.moves[(POP_CATEGORIES[c_from], POP_CATEGORIES[c_to])] += k
        H.cat[:] = newcat
        self.held_area = stack.sum(axis=0)

    def _pop_by_cat(self):
        H = self.H
        live = np.flatnonzero(H.alive[:H.n])
        pers = H.adults[live] + H.children[live] + H.cands[live] + H.celibs[live]
        c = np.bincount(H.cat[live], pers, len(POP_CATEGORIES))
        out = {POP_CATEGORIES[i]: float(c[i]) for i in range(len(POP_CATEGORIES))}
        out[town.TOWN] = float(self.T.pop) if hasattr(self, "T") else 0.0
        return out

    def _stocks(self):
        H = self.H
        live = slice(0, H.n)
        g = float((H.grain[live] * H.alive[live]).sum() + self.Lr.grain.sum()
                  + getattr(self.Lr, "alms", np.zeros(1)).sum()) if hasattr(self, "Lr") else 0.0
        T = getattr(self, "T", None)
        g += T.grain if T is not None else 0.0
        c = float((H.cloth[live] * H.alive[live]).sum() + (self.Lr.cloth.sum() if hasattr(self, "Lr") else 0.0))
        c += T.cloth if T is not None else 0.0
        return {"grain": g, "cloth": c}

    def _check_ledgers(self, closing_pop):
        f = self.flow
        L1 = self.L.physical
        L1.move("grain", "env", "economy", f["harvest"] + f["culled"] + f["grain_in"] + f.get("dairy", 0.0))
        L1.move("grain", "economy", "env", f["seed"] + f["consumed"] + f["spoiled"] + f["fodder"]
                + f["lord_use"] + f["escheat"] + f["grain_out"] + f["tax"] + f["ale"])
        L1.move("cloth", "env", "economy", f["cloth_made"] + f["cloth_in"])
        L1.move("cloth", "economy", "env", f["cloth_used"] + f.get("cloth_escheat", 0.0) + f["cloth_out"])
        # grain identity: culled animals enter as food and are eaten in the same step
        res = L1.check(self._stocks())
        self.ledger_res = dict(res)
        pop = self.L.population
        for i, c in enumerate(POP_CATEGORIES):
            pop.births[c] = self.births_by_cat[i]
            pop.deaths[c] = self.deaths_by_cat[i]
        pop.births[town.TOWN] = self.T.births
        pop.deaths[town.TOWN] = self.T.deaths
        for c, v in getattr(self, "migr", {}).items():
            pop.migr_in[c] = v[0]
            pop.migr_out[c] = v[1]
        self.migr = {}
        self.ledger_res.update({f"L4_{k}": v for k, v in pop.check(closing_pop).items()})
        self.ledger_res["L3"] = self.L.claims_check(self) if hasattr(self.L, "claims_check") else inst.claims_residual(self)

    def _record(self):
        H, P, p = self.H, self.P, self.p
        live = np.flatnonzero(H.alive[:H.n])
        pers = (H.adults + H.children + H.cands + H.celibs)[live]
        pop = float(pers.sum())
        r = self.rec
        farm = P.use != USE_WASTE
        farm_area = (P.area * farm).sum()
        mkt_area = inst.market_allocated_area(self)
        ag_days = self.own_days.sum() + self.hired_in.sum() + self.Lr.hired_days.sum() + self.Lr.service_days.sum()
        hired = self.hired_in.sum() + self.Lr.hired_days.sum()
        comp = (P.status == ST_LEASE_COMP)
        rent_acre = float((P.rent * comp).sum() / max((P.area * comp).sum(), EPS)) if comp.any() else 0.0
        out = self.flow["harvest"]
        worked = (P.holder >= 0) | (P.status == ST_DEMESNE)
        sown = float((((self.rot == 1) | (self.rot == 2)) & worked).dot(P.area))
        hstar = inst.h_star(self)
        held = self.held_area[live]
        holders = held > 0
        r["year"].append(self.year)
        r["pop"].append(pop + self.T.pop)        # D-13: the region's people, countryside and town
        r["pop_town"].append(float(self.T.pop))
        hv_ = max(float(self.flow["harvest"]), EPS)
        r["spoil_share"].append(float(self.flow["spoiled"]) / hv_)
        r["export_share"].append(float(self.flow["grain_out"]) / hv_)
        r["import_share"].append(float(self.flow.get("imports", 0.0)) / hv_)
        fa = (P.use == USE_ARABLE) | (P.use == USE_PASTURE)
        r["arable_share"].append(float(P.area[P.use == USE_ARABLE].sum() / max(P.area[fa].sum(), EPS)))
        r["dairy_share"].append(float(self.flow.get("dairy", 0.0)) / hv_)
        r["mig_to_town"].append(self.T.mig_in)
        r["mig_from_town"].append(self.T.mig_out)
        r["town_income_gap"].append((self.T.y_u - self.T.y_r) / max(self.T.y_r, EPS))
        r["hh"].append(live.size)
        r["landless_share"].append(float((~holders).mean()) if live.size else 0.0)
        r["mkt_land"].append(mkt_area / max(farm_area, EPS))
        r["wage_share"].append(hired / max(ag_days, EPS))
        r["pg_nom"].append(self.pg * self.P_level)
        r["pc_nom"].append(self.pc * self.P_level)
        r["wage_nom"].append(self.wage * self.pg * self.P_level)
        r["wage_real"].append(self.wage)          # grain wage: bushels per day
        r["wage_basket"].append(self.real_wage())
        hv = max(float(self.flow["harvest"]), EPS)
        r["tithe_share"].append(float(getattr(self, "flow_tithe", 0.0)) / hv)
        r["tax_share"].append(float(self.flow.get("tax", 0.0)) / hv)
        r["ale_pc"].append(float(self.flow["ale"]) / max(r["pop"][-1], 1.0))
        ss = getattr(self, "serv_stats", [0.0, 0.0])
        r["servant_share"].append(sum(ss) / max(r["pop"][-1], 1.0))
        r["servant_f_share"].append(ss[1] / max(sum(ss), 1.0))
        r["rent_acre"].append(rent_acre)
        r["rent_wage"].append(rent_acre / max(self.wage, EPS) if rent_acre > 0 else np.nan)
        r["output_pc"].append(out / max(pop, 1.0))
        r["N_mean"].append(float(P.N[P.use == USE_ARABLE].mean()) if (P.use == USE_ARABLE).any() else 0.0)
        r["oxen"].append(float(H.oxen[live].sum()))
        r["sheep"].append(float(H.sheep[live].sum()))
        r["kappa_mean"].append(float(H.kappa[live].mean()) if live.size else 0.0)
        r["comp_share"].append(float((H.rule[live] == RULE_COMP).mean()) if live.size else 0.0)
        r["W"].append(self.W_reg)
        r["plague"].append(self.plague_m)
        r["P_level"].append(self.P_level)
        r["yield_acre"].append(out / max(sown, EPS))
        r["dues_share"].append(inst.dues_share(self))
        r["holdings_lt_hstar"].append(float((held[holders] < hstar).mean()) if holders.any() else 0.0)
        r["holdings_ge_18"].append(float((held[holders] >= CONST["h7_mult"] * hstar).mean()) if holders.any() else 0.0)
        for k in ("colonised", "subdivided", "flights", "bindings", "withholds", "conversions", "exits"):
            r[k].append(self.counters[k])
        r["S_v"].append(float(self.S_v.mean()))
        r["F_mean"].append(float(self.Lr.F.mean()) if self.lords_on else 0.0)
        r["leases_comp"].append(int(comp.sum()))
        r["sown_area"].append(sown)
        tot_need = (self.A_win + self.A_spr)[live]
        ms = (self.missed["w"] * self.A_win + self.missed["s"] * self.A_spr)[live]
        r["missed"].append(float(ms.sum() / max(tot_need.sum(), EPS)))
        r["labour_used_share"].append(float(self.own_days[live].sum() + self.hired_out[live].sum()) / max(self.avail_days[live].sum(), EPS))
        r["byemp_days"].append(float(self.byemp[live].sum() / max(live.size, 1)))
        r["celibacy"].append(float(H.celibs[live].sum() / max(H.celibs[live].sum() + H.adults[live].sum(), 1)))
        r["hh_size"].append(pop / max(live.size, 1))
        r["harvest"].append(float(self.flow["harvest"]))
        r["marr_age"].append(float(getattr(self, "marr_age_obs", [np.nan])[0]))
        r["niche_avail"].append(float(getattr(self, "niche_avail", np.nan)))
        fs = getattr(self, "form_stats", (0.0, 0.0, 0.0))
        r["celib_share"].append(fs[2] / max(sum(fs), 1.0))
        r["yield_seed"].append(float(self.flow["harvest"]) / max(float(self.flow["seed"]), EPS))
        r["stocks_pre"].append(getattr(self, "stocks_pre", 0.0))
        r["pg_post"].append(getattr(self, "pg_post", self.pg))
        nd_mkt, nd_wage = inst.non_dispossessed(self)
        r["mkt_land_nd"].append(nd_mkt)
        r["wage_share_nd"].append(nd_wage)
        nominal = max(self.pg * self.P_level, EPS)
        cust = (P.status == ST_CUSTOMARY) & (P.holder >= 0)
        r["dues_real_acre"].append(float((P.dues_ua * cust).sum() / nominal / max((P.area * cust).sum(), EPS)))
        r["binding_serf"].append(float(((P.status == ST_SERF) & (P.holder >= 0)).sum()))
        ll = live[~holders]
        r["wage_income_landless"].append(float(self.hired_out[ll].sum() * self.wage / max(ll.size, 1)) if ll.size else 0.0)

    # per-household arrays held on the model (not in Households) that survive across years
    _HH_MODEL_ARRAYS = ("maint_undone", "held_area", "last_harvest", "seed_need", "A_win", "A_spr", "A_fal", "A_ara", "A_pas",
                        "ox_target", "sheep_cap", "manure_on", "harvest", "hired_out", "own_days", "sigma0",
                        "exaction_share")

    def _compact(self):
        H, P = self.H, self.P
        n_old = H.n
        remap = H.compact()
        keep = np.flatnonzero(remap >= 0)
        m = P.holder >= 0
        P.holder[m] = remap[P.holder[m]]
        for name in self._HH_MODEL_ARRAYS:
            a = getattr(self, name, None)
            if a is None or a.shape[0] < n_old:
                continue
            b = np.zeros_like(a)
            b[: keep.size] = a[keep]
            setattr(self, name, b)
        inst.after_compact(self, remap)

    def series(self):
        return {k: np.asarray(v, dtype=float) for k, v in self.rec.items()}
