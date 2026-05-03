import re
from sympy import (
    symbols,
    E,
    pi,
    I,
    sin,
    cos,
    tan,
    asin,
    acos,
    atan,
    sinh,
    cosh,
    tanh,
    exp,
    log,
    sqrt,
    Abs,
    factorial,
    conjugate,
    arg,
    re as sympy_re,
    im as sympy_im,
    Matrix,
    limit,
    Sum,
    oo,
    integrate,
    diff,
)
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
    function_exponentiation,
)

x = symbols("x")
y = symbols("y")

BASE_ENV = {
    "x": x,
    "y": y,
    "E": E,
    "pi": pi,
    "I": I,
    "i": I,
    "sin": sin,
    "cos": cos,
    "tan": tan,
    "asin": asin,
    "acos": acos,
    "atan": atan,
    "sinh": sinh,
    "cosh": cosh,
    "tanh": tanh,
    "exp": exp,
    "log": log,
    "ln": log,
    "sqrt": sqrt,
    "abs": Abs,
    "factorial": factorial,
    "conj": conjugate,
    "arg": arg,
    "Re": sympy_re,
    "Im": sympy_im,
    "Matrix": Matrix,
    "limit": limit,
    "Sum": Sum,
    "integrate": integrate,
    "diff": diff,
    "oo": oo,
    "inf": oo,
}

TRANSFORMS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
    function_exponentiation,
)


def _is_valid_symbol_name(name: str) -> bool:
    if not name:
        return False
    if name in ("x", "y"):
        return True
    if len(name) > 16:
        return False
    if not name[0].isalpha():
        return False
    for ch in name:
        if not (ch.isalnum() or ch == "_"):
            return False
    if name in BASE_ENV:
        return False
    return True


def _wrap_matrices(expr_str: str) -> str:
    result = []
    bracket_depth = 0
    wrap_stack = []
    for c in expr_str:
        if c == "[":
            if bracket_depth == 0:
                back = "".join(result).rstrip()
                if back.endswith("Matrix("):
                    wrap_stack.append(False)
                else:
                    result.append("Matrix(")
                    wrap_stack.append(True)
            bracket_depth += 1
            result.append(c)
        elif c == "]":
            result.append(c)
            bracket_depth -= 1
            if bracket_depth == 0:
                if wrap_stack and wrap_stack.pop():
                    result.append(")")
        else:
            result.append(c)
    return "".join(result)


def safe_parse(expr: str, extra_symbols: set[str] | None = None):
    if not isinstance(expr, str) or not expr.strip():
        raise ValueError("Expression is empty")

    def replace_superscripts(match):
        sup_to_normal = {
            "⁰": "0",
            "¹": "1",
            "²": "2",
            "³": "3",
            "⁴": "4",
            "⁵": "5",
            "⁶": "6",
            "⁷": "7",
            "⁸": "8",
            "⁹": "9",
            "ⁿ": "n",
            "ᵏ": "k",
            "ᵃ": "a",
            "ᵇ": "b",
            "ᵐ": "m",
            "ˣ": "x",
            "ʸ": "y",
        }
        chars = "".join(sup_to_normal.get(c, c) for c in match.group(0))
        return f"**{chars} "

    expr = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹ⁿᵏᵃᵇᵐˣʸ]+", replace_superscripts, expr)

    expr = re.sub(
        r"∫(.*?)\s*→\s*(.*?)\s*\((.*)\)\s*d(x|y)", r"integrate(\3, (\4, \1, \2))", expr
    )
    expr = re.sub(r"∫\((.*)\)d(x|y)", r"integrate(\1, \2)", expr)
    expr = re.sub(r"∑(.*?)\s*→\s*(.*?)\s*\((.*)\)", r"Sum(\3, (k, \1, \2))", expr)
    expr = re.sub(r"∂\((.*)\)/∂(x|y)", r"diff(\1, \2)", expr)
    expr = re.sub(r"lim\s+(x|y)\s*→\s*(.*?)\s*\((.*)\)", r"limit(\3, \1, \2)", expr)

    expr = re.sub(r"\|(.*?)\|", r"abs(\1)", expr)

    for k, v in {
        "√": "sqrt",
        "π": "pi",
        "θ": "theta",
        "α": "alpha",
        "β": "beta",
        "γ": "gamma",
        "δ": "delta",
        "ε": "epsilon",
        "μ": "mu",
        "σ": "sigma",
        "φ": "phi",
        "ω": "omega",
        "≤": "<=",
        "≥": ">=",
        "≠": "!=",
        "·": "*",
        "^": "**",
    }.items():
        expr = expr.replace(k, v)

    expr = _wrap_matrices(expr)

    env = dict(BASE_ENV)
    if extra_symbols:
        for s in extra_symbols:
            if _is_valid_symbol_name(s) and s not in env:
                env[s] = symbols(s)

    try:
        parsed = parse_expr(
            expr, local_dict=env, transformations=TRANSFORMS, evaluate=True
        )
    except IndexError:
        parsed = parse_expr(
            expr,
            local_dict=env,
            transformations=standard_transformations,
            evaluate=True,
        )

    return parsed


def discover_params(expressions: list[str]) -> list[str]:
    discovered = set()
    for expr in expressions:
        try:
            parsed = safe_parse(expr)
            for s in parsed.free_symbols:
                name = str(s)
                if name not in ("x", "y") and _is_valid_symbol_name(name):
                    discovered.add(name)
        except Exception:
            continue
    return sorted(discovered)
