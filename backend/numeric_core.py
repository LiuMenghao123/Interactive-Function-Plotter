import numpy as np
from sympy import lambdify
from .math_parser import safe_parse, x


def _build_numeric_fn(expr: str, sym_names: set[str], subs_map: dict):
    parsed = safe_parse(expr, extra_symbols=sym_names)
    parsed = parsed.subs(subs_map)
    fn = lambdify(x, parsed, modules=["numpy"])
    return fn


def _safe_eval_on_grid(fn, X: np.ndarray) -> np.ndarray:
    Y = fn(X)
    if np.isscalar(Y) or (isinstance(Y, np.ndarray) and Y.ndim == 0):
        Y = np.full_like(X, Y, dtype=float)

    Y = np.array(Y)
    if np.iscomplexobj(Y):
        Y = np.where(np.isfinite(Y.real) & (np.abs(Y.imag) < 1e-10), Y.real, np.nan)
    Y = Y.astype(float, copy=False)
    Y = np.where(np.isfinite(Y), Y, np.nan)
    return Y


def _num_derivative(Y: np.ndarray, X: np.ndarray) -> np.ndarray:
    d = np.gradient(Y, X)
    d = np.where(np.isfinite(d), d, np.nan)
    return d


def _find_roots_bisection(
    fn, a: float, b: float, fa: float, fb: float, max_iter: int = 60, tol: float = 1e-10
):
    if not np.isfinite(fa) or not np.isfinite(fb):
        return None
    if fa == 0.0:
        return a
    if fb == 0.0:
        return b
    if fa * fb > 0:
        return None
    lo, hi = a, b
    flo, fhi = fa, fb
    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        fmid = fn(mid)
        try:
            fmid = float(fmid)
        except Exception:
            return None
        if not np.isfinite(fmid):
            return None
        if abs(fmid) < tol or abs(hi - lo) < tol:
            return mid
        if flo * fmid <= 0:
            hi, fhi = mid, fmid
        else:
            lo, flo = mid, fmid
    return (lo + hi) / 2.0


def _dedupe_points(xs: list[float], eps: float = 1e-6) -> list[float]:
    xs2 = sorted([float(v) for v in xs if np.isfinite(v)])
    out = []
    for v in xs2:
        if not out or abs(v - out[-1]) > eps:
            out.append(v)
    return out


def _classify_extrema(X: np.ndarray, Y: np.ndarray, crit_xs: list[float]):
    out = []
    if len(X) < 5:
        return out
    for cx in crit_xs:
        if not np.isfinite(cx):
            continue
        i = int(np.searchsorted(X, cx))
        i = max(2, min(len(X) - 3, i))
        y0 = Y[i]
        if not np.isfinite(y0):
            continue
        yl = Y[i - 1]
        yr = Y[i + 1]
        if not (np.isfinite(yl) and np.isfinite(yr)):
            continue
        t = "flat"
        if y0 < yl and y0 < yr:
            t = "min"
        elif y0 > yl and y0 > yr:
            t = "max"
        out.append({"x": float(X[i]), "y": float(y0), "type": t})
    return out


def _trapz_integral(X: np.ndarray, Y: np.ndarray, a: float, b: float):
    lo = float(min(a, b))
    hi = float(max(a, b))
    m = (X >= lo) & (X <= hi) & np.isfinite(Y)
    if not np.any(m):
        return 0.0, lo, hi
    xx = X[m]
    yy = Y[m]
    if len(xx) < 2:
        return 0.0, lo, hi
    val = float(np.trapezoid(yy, xx))
    if a > b:
        val = -val
    return val, lo, hi
