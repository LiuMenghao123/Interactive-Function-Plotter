from ..api_common import *
from ..api_common import (
    _PLOT_MODULES,
    _find_roots_bisection,
    _dedupe_points,
    _classify_extrema,
    _trapz_integral,
    DESMOS_API_KEY,
)


@main_bp.get("/api/config")
def api_config():
    return jsonify({"ok": True, "desmosApiKey": DESMOS_API_KEY or ""})


@main_bp.post("/api/params")
def api_params():
    data = request.get_json(force=True, silent=True) or {}
    expressions = data.get("expressions")
    if not isinstance(expressions, list):
        expr = data.get("expr", "")
        expressions = [expr]

    processed_exprs = []
    for e in expressions:
        pe = expand_shortcuts(normalize_math(e))
        if "=" in pe and not any(
            k in pe.lower() for k in ["integrate", "limit", "sum"]
        ):
            processed_exprs.extend(pe.split("=", 1))
        else:
            processed_exprs.append(pe)
    all_params = discover_params(processed_exprs)
    filtered_params = [str(p) for p in all_params if str(p) not in ["x", "y", "E"]]

    defaults = []
    for p in filtered_params:
        defaults.append({"name": p, "min": -5, "max": 5, "step": 0.1, "value": 1.0})

    return jsonify({"ok": True, "params": defaults})


@lru_cache(maxsize=1024)
def cached_discover_params(expr_tuple):
    return discover_params(list(expr_tuple))


@lru_cache(maxsize=512)
def cached_lambdify(expr_str, variables_tuple):
    import sympy

    parsed_expr = sympy.sympify(expr_str)
    return sympy.lambdify(variables_tuple, parsed_expr, modules=["numpy"])


@lru_cache(maxsize=1024)
def get_compiled_math(expr, p_keys_tuple, is_implicit_req):
    p_keys = list(p_keys_tuple)
    if (
        "=" in expr
        and "integrate" not in expr
        and "limit" not in expr
        and "Sum" not in expr
    ):
        l_str, r_str = expr.split("=", 1)
        parsed_l = safe_parse(l_str, extra_symbols=set(p_keys) | {"y", "E"})
        parsed_r = safe_parse(r_str, extra_symbols=set(p_keys) | {"y", "E"})
        parsed = parsed_l - parsed_r
    else:
        parsed = safe_parse(expr, extra_symbols=set(p_keys) | {"y", "E"})
    parsed = parsed.subs(symbols("E"), E)
    is_imp = is_implicit_req or parsed.has(symbols("y"))
    if is_imp and not parsed.has(symbols("y")):
        parsed = parsed - symbols("y")
    latex_str = latex(parsed) + (" = 0" if is_imp else "")
    fn = lambdify(
        ["x", "y"] + p_keys if is_imp else ["x"] + p_keys, parsed, modules=_PLOT_MODULES
    )
    return latex_str, fn, is_imp


@main_bp.post("/api/plot")
def api_plot():
    data = request.get_json(force=True, silent=True) or {}
    functions = data.get("functions", [])
    x_min = to_float(data.get("xMin", -10))
    x_max = to_float(data.get("xMax", 10))
    y_min = to_float(data.get("yMin", x_min))
    y_max = to_float(data.get("yMax", x_max))
    n_points = int(data.get("nPoints", 1000))
    params = data.get("params", {})
    is_complex = bool(data.get("isComplex", False))

    all_exprs_for_params = []
    for f in functions:
        e = expand_shortcuts(normalize_math(f.get("expr", "")))
        if "=" in e and not any(k in e.lower() for k in ["integrate", "limit", "sum"]):
            all_exprs_for_params.extend(e.split("=", 1))
        else:
            all_exprs_for_params.append(e)
    detected_params = cached_discover_params(tuple(all_exprs_for_params))
    for p in detected_params:
        s_p = str(p)
        if s_p not in ["x", "y", "E"] and s_p not in params:
            params[s_p] = 1.0

    p_keys = sorted(params.keys())
    p_vals = [float(params[k]) for k in p_keys]

    X = np.linspace(float(x_min), float(x_max), max(50, min(5000, n_points)))

    res_implicit = 85 if n_points <= 300 else max(250, min(400, int(n_points / 3)))
    X_grid = np.linspace(float(x_min), float(x_max), res_implicit)
    Y_grid = np.linspace(float(y_min), float(y_max), res_implicit)
    XX, YY = np.meshgrid(X_grid, Y_grid)
    traces, errors, latex_list = [], [], []

    for idx, f in enumerate(functions):
        expr = expand_shortcuts(normalize_math(f.get("expr", "")))

        color = f.get("color")
        visible = bool(f.get("visible", True))
        is_implicit = bool(f.get("implicit", False))

        trace = {
            "name": f.get("name") or f"f{idx+1}",
            "visible": True if visible else "legendonly",
        }

        if not expr:
            latex_list.append("")
            traces.append({**trace, "x": [], "y": []})
            continue

        try:
            latex_str, fn, is_imp = get_compiled_math(
                expr, tuple(p_keys), bool(f.get("implicit", False))
            )
            is_implicit = is_imp
            latex_list.append(latex_str)

            if is_implicit:
                Z = fn(XX, YY, *p_vals)

                if np.isscalar(Z) or (isinstance(Z, np.ndarray) and Z.ndim == 0):
                    Z = np.full_like(XX, float(Z))

                trace.update(
                    {
                        "type": "contour",
                        "x": X_grid.tolist(),
                        "y": Y_grid.tolist(),
                        "z": [to_json_safe(row) for row in np.real(Z)],
                        "showscale": False,
                        "autocontour": False,
                        "ncontours": 1,
                        "contours": {
                            "start": 0,
                            "end": 0,
                            "size": 0.000001,
                            "coloring": "lines",
                            "showlabels": False,
                        },
                        "line": {"width": 3, "color": color if color else "#4f46e5"},
                        "hovertemplate": "x=%{x}<br>y=%{y}<extra></extra>",
                        "showlegend": False,
                        "connectgaps": False,
                    }
                )

                traces.append(trace)
                traces.append(
                    {
                        "type": "scatter",
                        "mode": "lines",
                        "x": [None],
                        "y": [None],
                        "name": trace["name"],
                        "line": {"color": color, "width": 2},
                        "visible": trace["visible"],
                        "showlegend": True,
                    }
                )
                continue
            else:
                Y_raw = fn(X, *p_vals)
                Y_test = np.atleast_1d(Y_raw)

                if Y_test.size == 0:
                    trace.update({"x": [], "y": []})
                    traces.append(trace)
                    continue

                y_limit = max(abs(float(x_min)), abs(float(x_max))) * 15
                if y_limit < 50:
                    y_limit = 50
                with np.errstate(invalid="ignore"):
                    Y_test = np.where(np.abs(Y_test) > y_limit, np.nan, Y_test)

                is_really_complex = np.iscomplexobj(Y_test) and np.any(
                    np.abs(np.imag(Y_test)) > 1e-10
                )
                is_constant = np.all(np.isclose(Y_test, Y_test[0], atol=1e-10))

                if is_complex and is_really_complex:
                    if is_constant:
                        px = float(np.real(Y_test[0]))
                        py = float(np.imag(Y_test[0]))
                        trace.update(
                            {
                                "type": "scatter",
                                "mode": "markers",
                                "x": [px],
                                "y": [py],
                                "marker": {
                                    "size": 15,
                                    "color": color,
                                    "symbol": "diamond",
                                    "line": {"width": 2, "color": "#ffffff"},
                                },
                                "hoverinfo": "all",
                            }
                        )
                    else:
                        X_origin = np.linspace(0, max(float(x_max), 0.1), len(X))
                        Y_comp = fn(X_origin, *p_vals)
                        trace.update(
                            {
                                "type": "scatter",
                                "mode": "lines",
                                "x": to_json_safe(np.real(Y_comp)),
                                "y": to_json_safe(np.imag(Y_comp)),
                                "line": {"color": color, "width": 3},
                            }
                        )
                else:
                    trace.update(
                        {
                            "type": "scatter",
                            "mode": "lines",
                            "x": np.round(X, 5).tolist(),
                            "y": to_json_safe(np.round(np.real(Y_test), 5)),
                            "line": {"color": color},
                        }
                    )

        except Exception as e:
            errors.append({"index": idx, "error": str(e)})
            if len(latex_list) <= idx:
                latex_list.append("")
            trace.update({"x": [], "y": []})

        traces.append(trace)

    return jsonify(
        {"ok": True, "traces": traces, "errors": errors, "latex_list": latex_list}
    )


@main_bp.post("/api/plot3d")
def api_plot3d():
    data = request.get_json(force=True, silent=True) or {}
    expr = expand_shortcuts(normalize_math(data.get("expr", "")))
    if not expr:
        return jsonify({"ok": False, "error": "Expression is empty"}), 400

    params = data.get("params", {})
    res_n = int(data.get("resolution", 50))

    search_exprs = expr.split("=", 1) if "=" in expr else [expr]
    detected_params = discover_params(search_exprs)
    for p in detected_params:
        s_p = str(p)
        if s_p not in ["x", "y", "E"] and s_p not in params:
            params[s_p] = 1.0

    p_keys = sorted(params.keys())
    p_vals = [float(params[k]) for k in p_keys]

    x_vals = np.linspace(-5, 5, res_n)
    y_vals = np.linspace(-5, 5, res_n)
    X, Y = np.meshgrid(x_vals, y_vals)

    try:
        parsed = safe_parse(expr, extra_symbols=set(p_keys) | {"y", "E"})
        parsed = parsed.subs(symbols("E"), E)
        fn = lambdify(["x", "y"] + p_keys, parsed, modules=_PLOT_MODULES)
        Z = fn(X, Y, *p_vals)

        if np.isscalar(Z) or (isinstance(Z, np.ndarray) and Z.ndim == 0):
            Z = np.full_like(X, float(Z))

        Z_safe = [to_json_safe(row) for row in np.array(Z)]

        return jsonify(
            {"ok": True, "z": Z_safe, "x": x_vals.tolist(), "y": y_vals.tolist()}
        )
    except Exception as e:
        return jsonify({"ok": False, "error": f"3D Syntax Error: {str(e)}"}), 400
