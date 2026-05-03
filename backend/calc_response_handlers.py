from .api_common import *
from .calc_integral_steps import append_integral_steps
from .math_parser import _wrap_matrices
import re


def handle_inequality(expr_str, want_detail):
    parsed = safe_parse(expr_str, extra_symbols={"E", "I", "i", "x", "y", "z"})
    res = reduce_inequalities(parsed, x)
    if res == True:
        res_str = r"x \in \mathbb{R}"
    elif res == False:
        res_str = r"\emptyset \text{ (No real solution)}"
    else:
        res_str = latex(res).replace("I", "i")
    steps = []
    if want_detail:
        steps.append(
            {"title": "Original Inequality", "latex": latex(parsed).replace("I", "i")}
        )
        if hasattr(parsed, "lhs") and hasattr(parsed, "rhs"):
            eq_expr = parsed.lhs - parsed.rhs
            from sympy import factor

            factored = factor(eq_expr)
            if factored != eq_expr:
                steps.append(
                    {
                        "title": "Factorize to find Critical Points",
                        "latex": f"{latex(factored).replace('I', 'i')} = 0",
                    }
                )
            else:
                steps.append(
                    {
                        "title": "Set to Zero for Boundaries",
                        "latex": f"{latex(eq_expr).replace('I', 'i')} = 0",
                    }
                )
            sols = solve(eq_expr, x)
            if sols:
                exact_sols = ", ".join([latex(s).replace("I", "i") for s in sols])
                steps.append(
                    {
                        "title": "Critical Boundaries (Roots)",
                        "latex": f"x \in \{{{exact_sols}\}}",
                    }
                )
        steps.append(
            {"title": "Determine Intervals & Final Solution", "latex": res_str}
        )
    return jsonify({"ok": True, "result": res_str, "steps": steps})


def handle_equation(expr_str, want_detail):
    l_str, r_str = expr_str.split("=", 1)
    left = safe_parse(l_str, extra_symbols={"E", "I", "i", "y", "z"})
    right = safe_parse(r_str, extra_symbols={"E", "I", "i", "y", "z"})
    eq_expr = left - right
    sols = solve(eq_expr, x)
    res = ", ".join([str(s.evalf(5)).replace("I", "i") for s in sols])
    res_str = f"x = {res}" if res else "No solutions"
    steps = []
    if want_detail:
        steps.append(
            {
                "title": "Standard Form (LHS - RHS = 0)",
                "latex": latex(eq_expr).replace("I", "i") + " = 0",
            }
        )
        expanded = eq_expr.expand()
        if expanded != eq_expr:
            steps.append(
                {
                    "title": "Expand Expression",
                    "latex": latex(expanded).replace("I", "i") + " = 0",
                }
            )
        from sympy import factor, Poly, degree

        expanded = eq_expr.expand()
        if expanded != eq_expr:
            steps.append(
                {
                    "title": "Expand Expression",
                    "latex": latex(expanded).replace("I", "i") + " = 0",
                }
            )
        factored = factor(eq_expr)
        if factored != expanded and factored != eq_expr:
            steps.append(
                {
                    "title": "Factorize",
                    "latex": latex(factored).replace("I", "i") + " = 0",
                }
            )
        elif eq_expr.is_polynomial(x) and degree(eq_expr, x) == 2:
            p = Poly(eq_expr, x)
            coeffs = p.all_coeffs()
            if len(coeffs) == 3:
                a_c, b_c, c_c = coeffs
                steps.append(
                    {
                        "title": "Apply Quadratic Formula",
                        "latex": f"x = \\frac{{-({latex(b_c)}) \\pm \\sqrt{{({latex(b_c)})^2 - 4({latex(a_c)})({latex(c_c)})}}}}{{2({latex(a_c)})}}",
                    }
                )
        if sols:
            exact_sols = ", ".join([latex(s).replace("I", "i") for s in sols])
            steps.append({"title": "Exact Roots", "latex": f"x \in \{{{exact_sols}\}}"})
            if res != exact_sols:
                steps.append({"title": "Numerical Approximation", "latex": res_str})
        else:
            steps.append(
                {"title": "Final Result", "latex": "\\text{No real solutions}"}
            )
    return jsonify({"ok": True, "result": res_str, "steps": steps})


def handle_general_expression(expr_str, raw_target, parts, cmd_used, cmd, want_detail):
    expr_str = _wrap_matrices(expr_str)
    parsed = safe_parse(
        expr_str, extra_symbols={"E", "I", "i", "n", "k", "a", "b", "y", "z", "Matrix"}
    )
    if hasattr(parsed, "subs"):
        parsed = parsed.subs(symbols("E"), E)
    final_res = parsed.doit() if hasattr(parsed, "doit") else parsed
    if hasattr(final_res, "simplify"):
        simpl_res = final_res.simplify()
        if simpl_res is not None:
            final_res = simpl_res
    try:
        if hasattr(final_res, "as_explicit"):
            final_res = final_res.as_explicit()
    except:
        pass
    exact_res = latex(final_res).replace("I", "i").replace("\\log", "\\ln")
    if (
        ("integrate" in expr_str.lower() or "int " in expr_str.lower())
        and ", (" not in expr_str
        and "+ C" not in exact_res
    ):
        exact_res += " + C"
    approx_res = None
    if cmd_used:
        if cmd in ["gcd", "lcm"]:
            args_str = ", ".join(parts[1:])
            interp_res = f"\\text{{{cmd}}}({args_str})"
        else:
            try:
                target_parsed = safe_parse(
                    raw_target,
                    extra_symbols={"E", "I", "i", "n", "k", "a", "b", "y", "z"},
                )
                interp_res = latex(target_parsed).replace("I", "i")
            except:
                interp_res = raw_target.replace("**", "^").replace("*", "")
    else:
        interp_res = latex(parsed).replace("I", "i")
    steps = []
    if want_detail:
        try:
            if cmd in ["int", "integrate"] or "integrate(" in expr_str:
                append_integral_steps(steps, expr_str, exact_res)
            elif cmd in ["diff", "d/dx", "derive", "der"] or "diff(" in expr_str:
                diff_match = re.search(r"diff\((.*),\s*([a-zA-Z_]\w*)\)", expr_str)
                if diff_match:
                    func_str, var_str = diff_match.groups()
                    from sympy import symbols as sympy_sym, Add

                    vv = sympy_sym(var_str)
                    fn_val = safe_parse(
                        func_str,
                        extra_symbols={"E", "I", "i", "n", "k", "a", "b", "y", "z"},
                    )
                    deriv = fn_val.diff(vv)
                    steps.append(
                        {
                            "title": "Original Function",
                            "latex": f"f({var_str}) = {latex(fn_val)}",
                        }
                    )
                    steps.append(
                        {
                            "title": "Differentiate Term-by-Term",
                            "latex": "\\text{Apply the derivative to each term separately.}",
                        }
                    )
                    power_rules = []
                    for term in Add.make_args(fn_val.expand()):
                        coeff, rest = term.as_coeff_Mul()
                        c_str = latex(coeff)
                        if rest == vv:
                            power_rules.append(f"{c_str if coeff != 1 else ''}")
                        elif rest.is_Pow and rest.base == vv and rest.exp.is_number:
                            power_rules.append(
                                f"{c_str + ' \\cdot ' if coeff != 1 else ''}{latex(rest.exp)} {var_str}^{{{latex(rest.exp-1)}}}"
                            )
                        elif rest == 1:
                            power_rules.append("0")
                        else:
                            power_rules = []
                            break
                    if power_rules:
                        steps.append(
                            {
                                "title": "Evaluate Coefficients & Exponents",
                                "latex": " + ".join(power_rules).replace("+ -", "- "),
                            }
                        )
                    steps.append({"title": "Simplify Result", "latex": exact_res})
            elif cmd in ["lim", "limit"] or "limit(" in expr_str:
                lim_match = re.search(r"limit\((.*),\s*(.*),\s*(.*)\)", expr_str)
                if lim_match:
                    func_str, var_str, targ_str = lim_match.groups()
                    fn_val = safe_parse(
                        func_str,
                        extra_symbols={"E", "I", "i", "n", "k", "a", "b", "y", "z"},
                    )
                    targ_val = safe_parse(targ_str)
                    steps.append(
                        {
                            "title": "Setup Limit",
                            "latex": f"\\lim_{{{var_str} \\to {latex(targ_val)}}} \\left( {latex(fn_val)} \\right)",
                        }
                    )
                    steps.append(
                        {
                            "title": "Evaluate Behavior",
                            "latex": f"\\text{{Check direct substitution as }} {var_str} \\text{{ approaches }} {latex(targ_val)}",
                        }
                    )
                    steps.append(
                        {
                            "title": "Resolve Indeterminate Forms",
                            "latex": "\\text{If } \\frac{0}{0} \\text{ or } \\frac{\\infty}{\\infty} \\text{, apply L'Hôpital's Rule or algebraic simplification.}",
                        }
                    )
                    steps.append({"title": "Final Limit", "latex": exact_res})
            elif cmd in ["sum", "summation"] or "Sum(" in expr_str:
                sum_match = re.search(
                    r"Sum\((.*),\s*\((.*),\s*(.*),\s*(.*)\)\)", expr_str
                )
                if sum_match:
                    func_str, var_str, a_str, b_str = sum_match.groups()
                    fn_val = safe_parse(
                        func_str,
                        extra_symbols={"E", "I", "i", "n", "k", "a", "b", "y", "z"},
                    )
                    steps.append(
                        {
                            "title": "Identify Series",
                            "latex": f"\\sum_{{{var_str}={a_str}}}^{{{b_str}}} \\left( {latex(fn_val)} \\right)",
                        }
                    )
                    steps.append(
                        {
                            "title": "Evaluate Terms",
                            "latex": "\\text{Expand the series or apply summation formulas.}",
                        }
                    )
                    steps.append({"title": "Calculate Sum", "latex": exact_res})
            elif cmd in ["fac", "factor"] or "factor(" in expr_str:
                steps.append(
                    {
                        "title": "Find Common Factors/Roots",
                        "latex": "\\text{Extract common terms and factor polynomials.}",
                    }
                )
                steps.append({"title": "Factored Form", "latex": exact_res})
            elif cmd in ["expand", "exp"] or "expand(" in expr_str:
                steps.append(
                    {
                        "title": "Distribute Terms",
                        "latex": "\\text{Apply distributive property and multiply terms.}",
                    }
                )
                steps.append({"title": "Expanded Form", "latex": exact_res})
            elif cmd in ["solve", "sol"]:
                steps.append(
                    {"title": "Formulate Equation", "latex": f"{interp_res} = 0"}
                )
                steps.append(
                    {
                        "title": "Isolate Variable",
                        "latex": "\\text{Move all terms to one side, factor the expression, or use numerical methods if non-algebraic.}",
                    }
                )
                steps.append({"title": "Compute Roots", "latex": exact_res})
            elif cmd in ["det"] or "det(" in expr_str:
                steps.append({"title": "Identify Matrix", "latex": interp_res})
                steps.append(
                    {
                        "title": "Calculate Determinant",
                        "latex": "\\text{Apply expansion by minors or diagonal products for 2x2/3x3.}",
                    }
                )
                steps.append({"title": "Result", "latex": exact_res})
            elif cmd in ["inv"] or "inv(" in expr_str or "**-1" in expr_str:
                steps.append({"title": "Identify Matrix", "latex": interp_res})
                steps.append(
                    {
                        "title": "Calculate Inverse",
                        "latex": "\\text{Compute adjugate matrix and divide by determinant.}",
                    }
                )
                steps.append({"title": "Result", "latex": exact_res})
            elif cmd in ["transpose", "tp"] or ".T" in expr_str:
                steps.append({"title": "Identify Matrix", "latex": interp_res})
                steps.append(
                    {
                        "title": "Swap Rows and Columns",
                        "latex": "\\text{Reflect elements across the main diagonal.}",
                    }
                )
                steps.append({"title": "Transposed Matrix", "latex": exact_res})
            elif cmd in ["trace", "tr"] or ".trace()" in expr_str:
                steps.append({"title": "Identify Matrix", "latex": interp_res})
                steps.append(
                    {
                        "title": "Sum Diagonal Elements",
                        "latex": "\\text{Add all elements on the main diagonal.}",
                    }
                )
                steps.append({"title": "Trace Value", "latex": exact_res})
            elif cmd in ["gcd", "lcm"]:
                args_str = ", ".join(parts[1:]) if len(parts) > 1 else ""
                steps.append(
                    {"title": "Identify Terms", "latex": f"\\text{{{cmd}}}({args_str})"}
                )
                steps.append(
                    {
                        "title": "Find Prime Factorization",
                        "latex": "\\text{Decompose each term into prime factors.}",
                    }
                )
                steps.append({"title": "Compute Value", "latex": exact_res})
            else:
                from sympy import MatrixBase

                mat_op_match = re.search(
                    r"(Matrix\([^)]+\))\s*([\*\+\-])\s*(Matrix\([^)]+\))", expr_str
                )
                if (
                    isinstance(final_res, MatrixBase) or "Matrix" in expr_str
                ) and mat_op_match:
                    mat1_str, op, mat2_str = mat_op_match.groups()
                    A = safe_parse(mat1_str, extra_symbols={"Matrix"})
                    B = safe_parse(mat2_str, extra_symbols={"Matrix"})
                    steps.append(
                        {
                            "title": "Setup Matrices",
                            "latex": f"{latex(A)} {op.replace('*', '\\cdot')} {latex(B)}",
                        }
                    )
                    rows_A, cols_A = A.shape
                    rows_B, cols_B = B.shape
                    lines = []
                    if op == "*" and cols_A == rows_B:
                        for i in range(rows_A):
                            row_strs = []
                            for j in range(cols_B):
                                terms = [
                                    f"({latex(A[i,k])}) \\cdot ({latex(B[k,j])})"
                                    for k in range(cols_A)
                                ]
                                row_strs.append(" + ".join(terms))
                            lines.append(" & ".join(row_strs))
                        mid_latex = (
                            "\\begin{pmatrix} "
                            + " \\\\ ".join(lines)
                            + " \\end{pmatrix}"
                        )
                        steps.append(
                            {
                                "title": "Dot Product (Row \\times Column)",
                                "latex": mid_latex,
                            }
                        )
                    elif op in ["+", "-"] and A.shape == B.shape:
                        for i in range(rows_A):
                            row_strs = []
                            for j in range(cols_A):
                                row_strs.append(f"{latex(A[i,j])} {op} {latex(B[i,j])}")
                            lines.append(" & ".join(row_strs))
                        mid_latex = (
                            "\\begin{pmatrix} "
                            + " \\\\ ".join(lines)
                            + " \\end{pmatrix}"
                        )
                        steps.append(
                            {"title": "Element-wise Operation", "latex": mid_latex}
                        )
                    steps.append({"title": "Final Result", "latex": exact_res})
                else:
                    if isinstance(final_res, MatrixBase) or "Matrix" in expr_str:
                        steps.append(
                            {
                                "title": "Matrix Operation",
                                "latex": "\\text{Evaluate the matrix properties or transformations.}",
                            }
                        )
                    else:
                        steps.append(
                            {
                                "title": "Simplify",
                                "latex": "\\text{Expand polynomials, reduce fractions, and combine like terms.}",
                            }
                        )
                    steps.append({"title": "Result", "latex": exact_res})
        except Exception:
            steps.append({"title": "Compute", "latex": exact_res})
    try:
        if not final_res.free_symbols:
            approx_res = str(final_res.evalf(6)).replace("I", "i")
    except:
        pass
    return jsonify(
        {
            "ok": True,
            "interpretation": None,
            "result": exact_res,
            "decimal": approx_res,
            "steps": steps,
        }
    )
