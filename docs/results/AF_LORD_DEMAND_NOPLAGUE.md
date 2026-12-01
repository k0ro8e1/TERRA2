# Audit-fixes + lord demand, no plague, within the 2.9–4.5 yield:seed window

Branch audit-fixes-lord-demand; 600 unfiltered prior draws (DRAW_SEED 20261130 and 20261201), arm (a), English corner, N = 1,000, 600 years, plague off. Window = median yield:seed over the last 10 burn-in years. Scripts: scripts/vw_noplague.py, scripts/vw_window_analyse.py.

### vw_afd_np1 + vw_afd_np2: 600 draws (0 errored, counted non-viable), all draws viable 0.788

- **settled ratio in 2.9–4.5:** 251/271 viable = 0.926 (95% 0.89–0.95); failures in burn-in 8, in run 12; median burn-in min 0.54, run min 0.94, final/t0 1.21
- **settled AND years 300–600 ratio in 2.9–4.5:** 217/226 viable = 0.960 (95% 0.93–0.98); failures in burn-in 5, in run 4; median burn-in min 0.56, run min 0.95, final/t0 1.24
  - 2.9–3.4: 94/104 = 0.90
  - 3.4–4.0: 95/104 = 0.91
  - 4.0–4.5: 62/63 = 0.98

Same 300 draws with the plague on (vw_af_demand): 112/140 in-window viable (0.80); without plague 126/140 (0.90).

The second window row needs a ratio for years 300–600, which runs that abort early lack, so it is biased upward.
