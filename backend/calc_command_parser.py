from .api_common import *
import re
import numpy as np

_PLOT_DEFAULT_MIN = "-10"
_PLOT_DEFAULT_MAX = "10"
_PLOT3D_DEFAULT_MIN = "-5"
_PLOT3D_DEFAULT_MAX = "5"
_IGNORED_IDENTIFIERS = {
    "sin",
    "cos",
    "tan",
    "cot",
    "sec",
    "csc",
    "asin",
    "acos",
    "atan",
    "acot",
    "asec",
    "acsc",
    "sinh",
    "cosh",
    "tanh",
    "asinh",
    "acosh",
    "atanh",
    "log",
    "ln",
    "exp",
    "sqrt",
    "root",
    "abs",
    "arg",
    "conj",
    "floor",
    "ceil",
    "min",
    "max",
    "pi",
    "e",
    "oo",
    "inf",
    "nan",
    "i",
    "integrate",
    "int",
    "limit",
    "lim",
    "diff",
    "derive",
    "der",
    "factor",
    "simplify",
    "series",
    "sum",
    "summation",
    "product",
    "prod",
    "gcd",
    "lcm",
    "solve",
    "sol",
    "expand",
    "apart",
    "pfrac",
    "together",
    "comb",
    "roots",
    "mean",
    "avg",
    "median",
    "std",
    "stats",
    "pfactors",
    "primefactors",
    "nextprime",
    "nprime",
    "divisors",
    "rank",
    "trace",
    "tr",
    "transpose",
    "tp",
    "id",
    "identity",
    "randm",
    "random",
    "matrix",
    "plot",
    "graph",
    "plot3d",
    "surf",
    "surface",
}


def _is_symbol_token(token):
    return re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", token or "") is not None


def _bad_request(message):
    return {"response": (jsonify({"ok": False, "error": message}), 400)}


def _extract_identifiers(expr):
    found = []
    for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", expr or ""):
        lower = token.lower()
        if lower in _IGNORED_IDENTIFIERS:
            continue
        if token not in found:
            found.append(token)
    return found


def _detect_plot_var(expr):
    ids = _extract_identifiers(expr)
    if ids:
        return ids[0]
    return "x"


def _detect_plot3d_vars(expr):
    ids = _extract_identifiers(expr)
    if len(ids) >= 2:
        return ids[0], ids[1]
    if len(ids) == 1:
        if ids[0] == "x":
            return "x", "y"
        if ids[0] == "y":
            return "x", "y"
        return ids[0], "y"
    return "x", "y"


def _parse_plot_command(parts):
    args = parts[1:]
    if not args:
        return None
    if len(args) >= 4 and _is_symbol_token(args[-3]):
        expr = " ".join(args[:-3]).strip()
        xvar, xmin, xmax = args[-3:]
        if expr:
            return f"plot({expr}, ({xvar}, {xmin}, {xmax}))"
    expr = " ".join(args).strip()
    if not expr:
        return None
    xvar = _detect_plot_var(expr)
    return f"plot({expr}, ({xvar}, {_PLOT_DEFAULT_MIN}, {_PLOT_DEFAULT_MAX}))"


def _parse_plot3d_command(parts):
    args = parts[1:]
    if not args:
        return None
    if len(args) >= 7 and _is_symbol_token(args[-6]) and _is_symbol_token(args[-3]):
        expr = " ".join(args[:-6]).strip()
        xvar, xmin, xmax, yvar, ymin, ymax = args[-6:]
        if expr:
            return f"plot3d({expr}, ({xvar}, {xmin}, {xmax}), ({yvar}, {ymin}, {ymax}))"
    expr = " ".join(args).strip()
    if not expr:
        return None
    xvar, yvar = _detect_plot3d_vars(expr)
    return f"plot3d({expr}, ({xvar}, {_PLOT3D_DEFAULT_MIN}, {_PLOT3D_DEFAULT_MAX}), ({yvar}, {_PLOT3D_DEFAULT_MIN}, {_PLOT3D_DEFAULT_MAX}))"


def preprocess_calc_request(data):
    raw_expr = data.get("expr", "").strip()
    want_detail = bool(data.get("detail", False))
    if raw_expr.lower().endswith("detail"):
        want_detail = True
        raw_expr = raw_expr[:-6].strip()
    expr_str = normalize_math(raw_expr)
    if not expr_str:
        return {"response": (jsonify({"ok": False, "error": "Empty expression"}), 400)}
    parts = expr_str.split()
    raw_target = expr_str
    cmd_used = False
    cmd = ""
    if len(parts) > 1:
        cmd = parts[0].lower()
        commands = [
            "int",
            "integrate",
            "lim",
            "limit",
            "diff",
            "d/dx",
            "d/dy",
            "d/dz",
            "derive",
            "der",
            "prime",
            "isprime",
            "fac",
            "factor",
            "sim",
            "simplify",
            "ser",
            "series",
            "sum",
            "summation",
            "prod",
            "product",
            "gcd",
            "lcm",
            "solve",
            "sol",
            "expand",
            "exp",
            "apart",
            "pfrac",
            "together",
            "comb",
            "roots",
            "mean",
            "avg",
            "median",
            "std",
            "stats",
            "pfactors",
            "primefactors",
            "nextprime",
            "nprime",
            "divisors",
            "rank",
            "trace",
            "tr",
            "transpose",
            "tp",
            "id",
            "identity",
            "randm",
            "random",
            "abs",
            "conj",
            "arg",
            "floor",
            "ceil",
            "min",
            "max",
            "plot",
            "graph",
            "plot3d",
            "surf",
            "surface",
        ]
        if cmd in commands:
            cmd_used = True
            raw_target = expr_str[len(parts[0]) :].strip()
        if cmd in ["int", "integrate"]:
            if len(parts) >= 5 and re.match(r"^[a-zA-Z]$", parts[-3]):
                expr_str = f"integrate({' '.join(parts[1:-3])}, ({parts[-3]}, {parts[-2]}, {parts[-1]}))"
            elif len(parts) >= 4 and not re.match(r"^[a-zA-Z]$", parts[-2]):
                expr_str = (
                    f"integrate({' '.join(parts[1:-2])}, (x, {parts[-2]}, {parts[-1]}))"
                )
            elif len(parts) >= 3 and re.match(r"^[a-zA-Z]$", parts[-1]):
                expr_str = f"integrate({' '.join(parts[1:-1])}, {parts[-1]})"
            else:
                expr_str = f"integrate({' '.join(parts[1:])}, x)"
        elif cmd in ["lim", "limit"]:
            if len(parts) >= 4 and re.match(r"^[a-zA-Z]$", parts[-2]):
                expr_str = f"limit({' '.join(parts[1:-2])}, {parts[-2]}, {parts[-1]})"
            elif len(parts) >= 3:
                expr_str = f"limit({' '.join(parts[1:-1])}, x, {parts[-1]})"
        elif cmd in ["diff", "d/dx"]:
            if len(parts) >= 3 and re.match(r"^[a-zA-Z]$", parts[-1]):
                expr_str = f"diff({' '.join(parts[1:-1])}, {parts[-1]})"
            else:
                expr_str = f"diff({' '.join(parts[1:])}, x)"
        elif cmd == "d/dy":
            expr_str = f"diff({' '.join(parts[1:])}, y)"
        elif cmd == "d/dz":
            expr_str = f"diff({' '.join(parts[1:])}, z)"
        elif cmd in ["prime", "isprime"]:
            expr_str = f"isprime({parts[1]})"
        elif cmd in ["fac", "factor"]:
            expr_str = f"factor({' '.join(parts[1:])})"
        elif cmd in ["sim", "simplify"]:
            expr_str = f"simplify({' '.join(parts[1:])})"
        elif cmd in ["ser", "series"]:
            if len(parts) >= 3:
                expr_str = f"series({' '.join(parts[1:-1])}, x, 0, {parts[-1]})"
        elif cmd in ["sum", "summation"]:
            if len(parts) >= 5:
                expr_str = f"Sum({' '.join(parts[1:-3])}, ({parts[-3]}, {parts[-2]}, {parts[-1]}))"
        elif cmd in ["prod", "product"]:
            if len(parts) >= 5:
                expr_str = f"Product({' '.join(parts[1:-3])}, ({parts[-3]}, {parts[-2]}, {parts[-1]}))"
        elif cmd in ["gcd", "lcm"]:
            if len(parts) >= 3:
                expr_str = f"{cmd}({','.join(parts[1:])})"
        elif cmd in ["solve", "sol"]:
            target = " ".join(parts[1:])
            if not any(op in target for op in ["=", "<", ">"]):
                target += "=0"
            if "=" in target:
                l_s, r_s = target.split("=", 1)
                expr_str = f"solve({l_s}-({r_s}), x)"
            else:
                expr_str = target
        elif cmd in ["expand", "exp"]:
            expr_str = f"expand({' '.join(parts[1:])})"
        elif cmd in ["apart", "pfrac"]:
            expr_str = f"apart({' '.join(parts[1:])})"
        elif cmd in ["together", "comb"]:
            expr_str = f"together({' '.join(parts[1:])})"
        elif cmd in ["roots"]:
            expr_str = f"roots({' '.join(parts[1:])})"
        elif cmd in ["mean", "avg"]:
            nums = [float(x) for x in parts[1:]]
            res_v = str(round(np.mean(nums), 6))
            steps = (
                [
                    {"title": "Data Array", "latex": str(nums)},
                    {"title": "Calculate Mean", "latex": res_v},
                ]
                if want_detail
                else []
            )
            return {"response": jsonify({"ok": True, "result": res_v, "steps": steps})}
        elif cmd in ["median"]:
            nums = [float(x) for x in parts[1:]]
            res_v = str(round(np.median(nums), 6))
            steps = (
                [
                    {"title": "Data Array", "latex": str(nums)},
                    {"title": "Calculate Median", "latex": res_v},
                ]
                if want_detail
                else []
            )
            return {"response": jsonify({"ok": True, "result": res_v, "steps": steps})}
        elif cmd in ["std"]:
            nums = [float(x) for x in parts[1:]]
            res_v = str(round(np.std(nums), 6))
            steps = (
                [
                    {"title": "Data Array", "latex": str(nums)},
                    {"title": "Calculate Std Dev", "latex": res_v},
                ]
                if want_detail
                else []
            )
            return {"response": jsonify({"ok": True, "result": res_v, "steps": steps})}
        elif cmd in ["pfactors", "primefactors"]:
            expr_str = f"primefactors({parts[1]})"
        elif cmd in ["nextprime"]:
            expr_str = f"nextprime({parts[1]})"
        elif cmd in ["nprime"]:
            expr_str = f"prime({parts[1]})"
        elif cmd in ["divisors"]:
            expr_str = f"divisors({parts[1]})"
        elif cmd in ["rank"]:
            expr_str = f"Matrix({' '.join(parts[1:])}).rank()"
        elif cmd in ["trace", "tr"]:
            expr_str = f"Matrix({' '.join(parts[1:])}).trace()"
        elif cmd in ["transpose", "tp"]:
            expr_str = f"Matrix({' '.join(parts[1:])}).T"
        elif cmd in ["derive", "der"]:
            expr_str = f"diff({' '.join(parts[1:])}, x)"
        elif cmd in ["stats"]:
            nums = [float(x) for x in parts[1:]]
            res_v = f"Mean: {round(np.mean(nums), 6)} | Median: {round(np.median(nums), 6)} | Std: {round(np.std(nums), 6)} | Sum: {round(sum(nums), 6)}"
            return {"response": jsonify({"ok": True, "result": res_v, "steps": []})}
        elif cmd in ["id", "identity"]:
            expr_str = f"eye({parts[1]})"
        elif cmd in ["randm", "random"]:
            expr_str = f"randMatrix({parts[1]})"
        elif cmd in ["abs", "conj", "arg", "floor", "ceil", "min", "max"]:
            expr_str = f"{cmd}({' '.join(parts[1:])})"
        elif cmd in ["plot", "graph"]:
            parsed = _parse_plot_command(parts)
            if not parsed:
                return _bad_request("Use: plot f(x) 或 plot f(x) x xmin xmax")
            expr_str = parsed
        elif cmd in ["plot3d", "surf", "surface"]:
            parsed = _parse_plot3d_command(parts)
            if not parsed:
                return _bad_request(
                    "Use: plot3d f(x,y) 或 plot3d f(x,y) x xmin xmax y ymin ymax"
                )
            expr_str = parsed
    return {
        "response": None,
        "raw_expr": raw_expr,
        "want_detail": want_detail,
        "expr_str": expr_str,
        "parts": parts,
        "raw_target": raw_target,
        "cmd_used": cmd_used,
        "cmd": cmd,
    }
