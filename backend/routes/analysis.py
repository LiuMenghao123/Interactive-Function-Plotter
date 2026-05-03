from ..api_common import *
from ..api_common import (
    _PLOT_MODULES,
    _find_roots_bisection,
    _dedupe_points,
    _classify_extrema,
    _trapz_integral,
)


@main_bp.post("/api/analyze")
def api_analyze():
    data = request.get_json(force=True, silent=True) or {}
    expr = expand_shortcuts(normalize_math(data.get("expr", "")))
    if not expr:
        return jsonify({"ok": False, "error": "Expression is empty"}), 400
    x_min, x_max = to_float(data.get("xMin", -10)), to_float(data.get("xMax", 10))
    n_points = int(data.get("nPoints", 1200))
    params = data.get("params", {})

    search_exprs = expr.split("=", 1) if "=" in expr else [expr]
    detected_params = discover_params(search_exprs)
    for p in detected_params:
        s_p = str(p)
        if s_p not in ["x", "y", "E"] and s_p not in params:
            params[s_p] = 1.0

    p_keys = sorted(params.keys())
    p_vals = [float(params[k]) for k in p_keys]

    show_d1 = bool(data.get("showD1", True))
    show_d2 = bool(data.get("showD2", False))
    show_markers = bool(data.get("showMarkers", True))
    a_lim = to_float(data.get("a", None))
    b_lim = to_float(data.get("b", None))
    do_integral = (
        bool(data.get("doIntegral", False)) and a_lim is not None and b_lim is not None
    )
    X = np.linspace(float(x_min), float(x_max), int(n_points))
    try:
        fn_sym = safe_parse(expr, extra_symbols=set(p_keys) | {"E"})
        fn_sym = fn_sym.subs(symbols("E"), E)
        formula_latex = latex(fn_sym)

        fn_num = lambdify(["x"] + p_keys, fn_sym, modules=_PLOT_MODULES)
        Y = fn_num(X, *p_vals)

        d1_sym = fn_sym.diff(x)
        d2_sym = fn_sym.diff(x, 2)

        fn_d1 = lambdify(["x"] + p_keys, d1_sym, modules=_PLOT_MODULES)
        fn_d2 = lambdify(["x"] + p_keys, d2_sym, modules=_PLOT_MODULES)
        d1 = fn_d1(X, *p_vals)
        d2 = fn_d2(X, *p_vals)
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400

    roots = []
    for i in range(len(X) - 1):
        y0, y1 = Y[i], Y[i + 1]
        if np.isfinite(y0) and np.isfinite(y1) and y0 * y1 < 0:
            r = _find_roots_bisection(
                lambda v: fn_num(v, *p_vals),
                float(X[i]),
                float(X[i + 1]),
                float(y0),
                float(y1),
            )
            if r is not None:
                roots.append(float(r))
    roots = _dedupe_points(roots, eps=(abs(x_max - x_min) / float(n_points)) * 2.0)
    root_pts = [
        {"x": r, "y": float(fn_num(r, *p_vals))}
        for r in roots
        if np.isfinite(float(fn_num(r, *p_vals)))
    ]

    crit = []
    for i in range(len(X) - 1):
        if np.isfinite(d1[i]) and np.isfinite(d1[i + 1]) and d1[i] * d1[i + 1] < 0:
            crit.append(float((X[i] + X[i + 1]) / 2.0))
    extrema = _classify_extrema(X, Y, _dedupe_points(crit))

    integral, shade = None, None
    if do_integral:
        val, lo, hi = _trapz_integral(X, Y, float(a_lim), float(b_lim))
        integral = {"a": float(a_lim), "b": float(b_lim), "value": float(val)}
        m = (X >= lo) & (X <= hi)
        shade = {"x": X[m].tolist(), "y": to_json_safe(Y[m])}

    traces = []
    if show_d1:
        traces.append(
            {
                "x": X.tolist(),
                "y": to_json_safe(d1),
                "name": "f'(x)",
                "line": {"color": "#7dffb0"},
            }
        )
    if show_d2:
        traces.append(
            {
                "x": X.tolist(),
                "y": to_json_safe(d2),
                "name": "f''(x)",
                "line": {"color": "#ffd36a", "dash": "dot"},
            }
        )

    marker_traces = []
    if show_markers:
        if root_pts:
            marker_traces.append(
                {
                    "x": [p["x"] for p in root_pts],
                    "y": [p["y"] for p in root_pts],
                    "mode": "markers",
                    "name": "roots",
                }
            )
        if extrema:
            marker_traces.append(
                {
                    "x": [p["x"] for p in extrema],
                    "y": [p["y"] for p in extrema],
                    "mode": "markers",
                    "name": "extrema",
                }
            )

    shade_trace = (
        {
            "type": "scatter",
            "x": shade["x"],
            "y": shade["y"],
            "fill": "tozeroy",
            "fillcolor": "rgba(0, 223, 216, 0.3)",
            "line": {"width": 0},
            "name": "area",
        }
        if shade
        else None
    )
    return jsonify(
        {
            "ok": True,
            "latex": formula_latex,
            "roots": root_pts,
            "extrema": extrema,
            "integral": integral,
            "traces": traces,
            "markerTraces": marker_traces,
            "shadeTrace": shade_trace,
        }
    )
