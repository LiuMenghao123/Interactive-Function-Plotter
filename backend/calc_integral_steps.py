from .api_common import *
import re

from .calc_integral_cases_basic import build_basic_integral_case
from .calc_integral_cases_college import (
    build_college_integral_case,
    build_special_definite_case,
)


def _lx(obj):
    return latex(obj).replace(r"\log", r"\ln")


def _looks_like_bound(token):
    token = (token or "").strip()
    return bool(
        re.match(
            r"^[+\-]?(?:\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?|pi|oo|inf|∞)$", token, re.I
        )
    )


def _parse_integral_request(expr_str):
    s = (expr_str or "").strip()

    m_def = re.fullmatch(r"integrate\((.*),\s*\((.*),\s*(.*),\s*(.*)\)\)", s)
    if m_def:
        integrand_str, var_str, a_str, b_str = m_def.groups()
        return {
            "kind": "definite",
            "integrand": integrand_str.strip(),
            "var": var_str.strip(),
            "a": a_str.strip(),
            "b": b_str.strip(),
        }

    m_indef = re.fullmatch(r"integrate\((.*),\s*([a-zA-Z_]\w*)\)", s)
    if m_indef:
        integrand_str, var_str = m_indef.groups()
        return {
            "kind": "indefinite",
            "integrand": integrand_str.strip(),
            "var": var_str.strip(),
        }

    short = s
    if short.startswith("∫"):
        short = "int " + short[1:].strip()

    if re.match(r"^int\b", short, re.I):
        body = re.sub(r"^int\b", "", short, flags=re.I).strip()
        parts = body.split()
        if (
            len(parts) >= 3
            and _looks_like_bound(parts[-2])
            and _looks_like_bound(parts[-1])
        ):
            integrand_str = " ".join(parts[:-2]).strip()
            return {
                "kind": "definite",
                "integrand": integrand_str,
                "var": "x",
                "a": parts[-2],
                "b": parts[-1],
            }
        return {"kind": "indefinite", "integrand": body, "var": "x"}

    return None


def _build_manual_case(fn_val, vv):
    for builder in (build_basic_integral_case, build_college_integral_case):
        case = builder(fn_val, vv)
        if case:
            return case
    return None


def get_integration_steps_list(func, var):
    """
    Keep the original SymPy-manual-integrate fallback, but only as a fallback.
    The user requested that common cases be much more detailed, so the main
    pipeline now prefers the manual case libraries first.
    """
    try:
        from sympy import log
        from sympy.integrals.manualintegrate import integral_steps, manualintegrate

        rule = integral_steps(func, var)
        step_list = []

        def traverse(r):
            if not r:
                return None

            r_name = r.__class__.__name__

            if r_name == "ConstantRule":
                res = r.integrand * var
                step_list.append(
                    {
                        "title": "Constant Rule",
                        "latex": f"\\int {latex(r.integrand)} \\, d{var} = {latex(res)}",
                    }
                )
                return res

            if (
                r_name == "ConstantTimesRule"
                and hasattr(r, "constant")
                and hasattr(r, "other")
            ):
                step_list.append(
                    {
                        "title": "Constant Multiple",
                        "latex": f"\\int \\left({latex(r.constant * r.other)}\\right) \\, d{var} = {latex(r.constant)} \\int \\left({latex(r.other)}\\right) \\, d{var}",
                    }
                )
                sub_res = traverse(getattr(r, "substep", None))
                if sub_res is None:
                    sub_res = manualintegrate(r.other, var)
                res = r.constant * sub_res
                step_list.append(
                    {
                        "title": "Apply Constant Multiple",
                        "latex": f"{latex(r.constant)}\\left({latex(sub_res)}\\right) = {latex(res)}",
                    }
                )
                return res

            if r_name == "PowerRule" and hasattr(r, "base") and hasattr(r, "exp"):
                if r.exp == -1:
                    res = log(r.base)
                else:
                    res = r.base ** (r.exp + 1) / (r.exp + 1)
                step_list.append(
                    {
                        "title": "Power Rule",
                        "latex": f"\\int {latex(r.base)}^{{{latex(r.exp)}}} \\, d{var} = {latex(res)}",
                    }
                )
                return res

            if r_name == "AddRule" and hasattr(r, "substeps"):
                step_list.append(
                    {
                        "title": "Sum Rule",
                        "latex": "\\text{Integrate term by term: } \\int (f + g) = \\int f + \\int g",
                    }
                )
                parts = []
                for sub in r.substeps:
                    sub_res = traverse(sub)
                    if sub_res is not None:
                        parts.append(sub_res)
                if parts:
                    total = parts[0]
                    for p in parts[1:]:
                        total += p
                    step_list.append({"title": "Combine Terms", "latex": _lx(total)})
                    return total
                return None

            if r_name == "URule" and hasattr(r, "u_func"):
                step_list.append(
                    {
                        "title": "U-Substitution",
                        "latex": f"\\text{{Let }} u = {latex(r.u_func)}, \\quad du = {latex(r.u_func.diff(var))} \\, d{var}",
                    }
                )
                sub_res = traverse(getattr(r, "substep", None))
                res = manualintegrate(r.integrand, var)
                if sub_res is not None:
                    step_list.append(
                        {
                            "title": "Back-Substitution",
                            "latex": f"\\text{{Replace }} u \\text{{ with }} {latex(r.u_func)}",
                        }
                    )
                return res

            if r_name == "PartsRule" and hasattr(r, "u") and hasattr(r, "dv"):
                step_list.append(
                    {
                        "title": "Integration by Parts",
                        "latex": f"\\begin{{aligned}} u &= {latex(r.u)} & dv &= {latex(r.dv)} \\, d{var} \\\\ du &= {latex(r.u.diff(var))} \\, d{var} & v &= {latex(r.v)} \\end{{aligned}}",
                    }
                )
                step_list.append(
                    {
                        "title": "Apply Parts Formula",
                        "latex": f"{latex(r.u * r.v)} - \\int \\left({latex(r.v * r.u.diff(var))}\\right) \\, d{var}",
                    }
                )
                traverse(getattr(r, "substep", None))
                return manualintegrate(r.integrand, var)

            if r_name == "RewriteRule" and hasattr(r, "rewritten"):
                step_list.append(
                    {
                        "title": "Rewrite Integrand",
                        "latex": f"\\int \\left({latex(r.rewritten)}\\right) \\, d{var}",
                    }
                )
                sub_res = traverse(getattr(r, "substep", None))
                if sub_res is not None:
                    return sub_res
                return manualintegrate(r.integrand, var)

            if r_name == "TrigRule" and hasattr(r, "integrand"):
                res = manualintegrate(r.integrand, var)
                step_list.append(
                    {
                        "title": "Trigonometric Integral",
                        "latex": f"\\int \\left({latex(r.integrand)}\\right) \\, d{var} = {latex(res)}",
                    }
                )
                return res

            if (
                r_name == "AlternativeRule"
                and hasattr(r, "alternatives")
                and r.alternatives
            ):
                return traverse(r.alternatives[0])

            if hasattr(r, "substep"):
                return traverse(r.substep)

            if hasattr(r, "substeps"):
                last_res = None
                for sub in r.substeps:
                    last_res = traverse(sub)
                return last_res

            if hasattr(r, "integrand"):
                return manualintegrate(r.integrand, var)

            return None

        traverse(rule)

        res = []
        seen = set()
        for s in step_list:
            key = (s["title"], s["latex"])
            if key not in seen:
                seen.add(key)
                res.append(s)
        return res
    except Exception:
        return []


def append_integral_steps(steps, expr_str, exact_res):
    parsed = _parse_integral_request(expr_str)
    if not parsed:
        return

    from sympy import symbols as sympy_sym
    from sympy import integrate as sympy_int

    var_str = parsed["var"]
    vv = sympy_sym(var_str)
    fn_val = safe_parse(
        parsed["integrand"], extra_symbols={"E", "I", "i", "n", "k", "a", "b", "y", "z"}
    )

    if parsed["kind"] == "definite":
        a_val = safe_parse(parsed["a"])
        b_val = safe_parse(parsed["b"])

        special = build_special_definite_case(fn_val, vv, a_val, b_val)
        if special:
            steps.extend(special["steps"])
            steps.append({"title": "Final Answer", "latex": special["exact_latex"]})
            return

        manual = _build_manual_case(fn_val, vv)
        if manual:
            anti = manual["antiderivative"]
            steps.append(
                {
                    "title": "Recognize a Definite Integral",
                    "latex": f"\\int_{{{_lx(a_val)}}}^{{{_lx(b_val)}}} \\left({_lx(fn_val)}\\right)\,d{var_str}",
                }
            )
            steps.append(
                {
                    "title": "Find an Antiderivative First",
                    "latex": f"\\text{{We first compute }}F({var_str})=\\int \\left({_lx(fn_val)}\\right)\,d{var_str}",
                }
            )
            steps.extend(manual["steps"])
            F_x = _lx(anti)
            F_b = _lx(anti.subs(vv, b_val))
            F_a = _lx(anti.subs(vv, a_val))
            steps.append(
                {"title": "State the Antiderivative", "latex": f"F({var_str}) = {F_x}"}
            )
            steps.append(
                {
                    "title": "Apply the Fundamental Theorem of Calculus",
                    "latex": f"\\int_{{{_lx(a_val)}}}^{{{_lx(b_val)}}} \\left({_lx(fn_val)}\\right)\,d{var_str} = F({_lx(b_val)}) - F({_lx(a_val)})",
                }
            )
            steps.append(
                {
                    "title": "Substitute the Upper Limit",
                    "latex": f"F({_lx(b_val)}) = {F_b}",
                }
            )
            steps.append(
                {
                    "title": "Substitute the Lower Limit",
                    "latex": f"F({_lx(a_val)}) = {F_a}",
                }
            )
            steps.append(
                {
                    "title": "Subtract",
                    "latex": f"{F_b} - \\left({F_a}\\right) = {exact_res}",
                }
            )
            return

        anti = sympy_int(fn_val, vv)
        F_x = _lx(anti)
        F_b = _lx(anti.subs(vv, b_val))
        F_a = _lx(anti.subs(vv, a_val))

        steps.append(
            {
                "title": "Recognize a Definite Integral",
                "latex": f"\\int_{{{_lx(a_val)}}}^{{{_lx(b_val)}}} \\left({_lx(fn_val)}\\right)\,d{var_str}",
            }
        )

        adv_steps = get_integration_steps_list(fn_val, vv)
        if adv_steps:
            steps.append(
                {
                    "title": "Find an Antiderivative",
                    "latex": f"F({var_str}) = \\int \\left({_lx(fn_val)}\\right)\,d{var_str}",
                }
            )
            steps.extend(adv_steps)
            steps.append(
                {"title": "State the Antiderivative", "latex": f"F({var_str}) = {F_x}"}
            )
        else:
            steps.append(
                {"title": "Find an Antiderivative", "latex": f"F({var_str}) = {F_x}"}
            )

        steps.append(
            {
                "title": "Apply the Fundamental Theorem of Calculus",
                "latex": f"\\int_{{{_lx(a_val)}}}^{{{_lx(b_val)}}} \\left({_lx(fn_val)}\\right)\,d{var_str} = F({_lx(b_val)}) - F({_lx(a_val)})",
            }
        )
        steps.append(
            {
                "title": "Substitute the Limits",
                "latex": f"F({_lx(b_val)}) = {F_b},\quad F({_lx(a_val)}) = {F_a}",
            }
        )
        steps.append(
            {
                "title": "Final Calculation",
                "latex": f"{F_b} - \\left({F_a}\\right) = {exact_res}",
            }
        )
        return

    manual = _build_manual_case(fn_val, vv)
    if manual:
        steps.append(
            {
                "title": "Set Up the Integral",
                "latex": f"\\int \\left({_lx(fn_val)}\\right)\,d{var_str}",
            }
        )
        steps.extend(manual["steps"])
        final_latex = _lx(manual["antiderivative"]) + " + C"
        steps.append({"title": "Final Answer", "latex": final_latex})
        return

    steps.append(
        {
            "title": "Set Up the Integral",
            "latex": f"\\int \\left({_lx(fn_val)}\\right)\,d{var_str}",
        }
    )

    adv_steps = get_integration_steps_list(fn_val, vv)
    if adv_steps:
        steps.extend(adv_steps)
        final_latex = exact_res if "+ C" in exact_res else exact_res + " + C"
        steps.append({"title": "Final Answer", "latex": final_latex})
    else:
        final_latex = exact_res if "+ C" in exact_res else exact_res + " + C"
        steps.append({"title": "Final Answer", "latex": final_latex})
