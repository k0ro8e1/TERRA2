# TERRA2

A descriptive agent-based model of the transition from feudalism to capitalism, built theory-first in frozen stages. "Descriptive" means it tries to reproduce general empirical tendencies by emergence, not to fit a calendar of English history.

Stage 1a asks one question (**H-1a**): inside one agrarian region, can market compulsion emerge from non-market rules once tenure-conversion channels are open? And can that be told apart from exogenous enclosure, from soil dynamics, and from the hand-set strength of villages and lords?

## Status

| Bundle | Contents | State |
|---|---|---|
| 1a.1 | Sources and skeleton: register, state, ledgers, lint, tests | **done** |
| 1a.2 | Physical world and demography (no lords) | next |
| 1a.3 | Lords, dues, tenure, enforcement, resistance, flight, UA and P_t | — |
| 1a.4 | κ, rule sets, leases, market, arms (L)/(0), routes (a)/(d) | — |
| 1a.5 | Observation, nulls, experiments, protocol, confirmatory run | — |
| 1a.6 | Household (ages and sexes) variant | — |

## Layout

- `terra2/register.py`: every parameter, with class (fr / ev / struct / diag), prior, source and confidence. The only place numeric constants with model meaning may live; a test fails on bare literals elsewhere.
- `terra2/state.py`: structure-of-arrays state on a plot lattice.
- `terra2/ledgers.py`: the six accounting identities (L1-L6).
- `terra2/_jit.py`: numba if installed, plain Python otherwise.
- `docs/stage1a_spec.md`: the build specification (v1.2).
- `docs/REGISTER.md`: the generated parameter table and counts.
- `docs/sources/`: the Bundle 1a.1 sourcing reports.
- `docs/reviews/`: the two independent spec reviews.

## Running

```
pip install -e .[fast]      # numba optional
pytest -q
python -m terra2.register   # parameter counts
```

Parameter ceiling: 40 free parameters (currently 30 core, 32 with households). The effective count, which also counts wide evidenced priors, is reported (about 88) but not capped.
