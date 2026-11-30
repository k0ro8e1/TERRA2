"""Quick centre-value check around the pandemic (seeds 0 and 2, arm (a), English corner, N = 1,000)."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.model import Model, Config  # noqa: E402

for s in (0, 2):
    m = Model(Config(arm="a", corner="en", n_hh=1000, years=600, seed=s))
    m.run()
    r = {k: np.asarray(v, float) for k, v in m.rec.items()}
    t = [e for e in m.events if e[1] == "pandemic"][0][0]
    w = lambda k, a, b: float(np.nanmean(r[k][max(a, 0):b])) if k in r else np.nan
    print(f"seed {s} pandemic {t} burn-min/start {m.burn['pop'].min() / m.pop_start:.2f} t0/start {m.pop0 / m.pop_start:.2f} "
          f"ledgers {max(m.ledger_res.values()):.1e} viable {min(r['pop']) >= 0.2 * m.pop0}")
    pre = lambda k: w(k, t - 30, t)
    for lab, (a, b) in [("pre", (t - 30, t)), ("+1-30", (t + 1, t + 31)), ("+31-100", (t + 31, t + 101)), ("+101-300", (t + 101, t + 301))]:
        extra = " ".join(f"{k} {w(k, a, b):.3g}" for k in sys.argv[1:])
        print(f"  {lab:9s} pop/t0 {w('pop', a, b) / m.pop0:.2f} wage_basket x{w('wage_basket', a, b) / pre('wage_basket'):.2f} "
              f"rent {w('rent_acre', a, b):.2f} marr {w('marr_age', a, b):.1f} landless {w('landless_share', a, b):.2f} "
              f"out_pc {w('output_pc', a, b):.1f} {extra}")
