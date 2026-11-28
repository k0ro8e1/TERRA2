"""Optional numba acceleration (spec v1.2 §5).

``njit`` compiles with numba when it is installed and returns the plain Python function otherwise, so the
model runs anywhere and only its speed depends on numba.
"""
try:
    from numba import njit as _numba_njit
    HAVE_NUMBA = True
except ImportError:  # pragma: no cover - exercised only where numba is absent
    HAVE_NUMBA = False


def njit(*args, **kwargs):
    if HAVE_NUMBA:
        kwargs.setdefault("cache", True)
        return _numba_njit(*args, **kwargs)
    if len(args) == 1 and callable(args[0]) and not kwargs:
        return args[0]
    return lambda f: f
