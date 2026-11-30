"""Economy check: spoilage, trade, stocks, land use (centre seeds 0 and 2)."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from terra2.model import Model, Config  # noqa: E402
from terra2.state import USE_ARABLE, USE_PASTURE  # noqa: E402

for s in (0, 2):
    m = Model(Config(arm="a", corner="en", n_hh=1000, years=600, seed=s))
    rows = []
    for y in range(600):
        m.step()
        f, P, H = m.flow, m.P, m.H
        al = np.flatnonzero(H.alive[: H.n])
        hv = max(f["harvest"], 1.0)
        farm = (P.use == USE_ARABLE) | (P.use == USE_PASTURE)
        rows.append(dict(spoil=f["spoiled"] / hv, g_in=f["grain_in"] / hv, g_out=f["grain_out"] / hv,
                         wool_x=getattr(m, "wool_export", 0.0) / max(m.rec["pop"][-1], 1.0),
                         imports=f.get("imports", 0.0) / hv, lord_stock=float(m.Lr.grain.sum()) / hv,
                         hh_stock=float(H.grain[al].sum()) / hv, pcpg=m.pc / m.pg,
                         arable=float(P.area[P.use == USE_ARABLE].sum() / P.area[farm].sum()),
                         town=m.T.pop / max(m.rec["pop"][-1], 1.0), dairy=f.get("dairy", 0.0) / hv,
                         brew=f.get("brew_days", 0.0) / max(m.rec["pop"][-1], 1.0)))
    t = [e for e in m.events if e[1] == "pandemic"][0][0]
    print(f"seed {s} pandemic {t}")
    for lab, (a, b) in [("pre", (t - 30, t)), ("+1-30", (t + 1, t + 31)), ("+101-300", (t + 101, t + 301))]:
        print(f"  {lab:9s}", " ".join(f"{k} {np.mean([r[k] for r in rows[a:b]]):.3g}" for k in rows[0]))
