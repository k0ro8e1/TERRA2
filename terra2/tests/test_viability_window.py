"""viability-window: viability is measured from the start of the burn-in, and burn-in years count."""
import numpy as np

from terra2 import observe as O
from terra2.register import build_stage1a


def test_burn_in_collapse_is_not_viable():
    R = build_stage1a()
    p = type("P", (), {"viability_floor": R["viability_floor"]})
    run = {"pop": np.full(100, 50.0)}           # flat after t0 ...
    burn = np.linspace(1000.0, 50.0, 50)        # ... but it lost 95% in the burn-in
    assert O.viable(run, 50.0, p, {})           # look-1 rule: judged against the survivors
    assert not O.viable(run, 1000.0, p, {}, burn)


def test_healthy_burn_in_is_viable():
    R = build_stage1a()
    p = type("P", (), {"viability_floor": R["viability_floor"]})
    assert O.viable({"pop": np.full(100, 900.0)}, 1000.0, p, {}, np.linspace(1000.0, 900.0, 50))
