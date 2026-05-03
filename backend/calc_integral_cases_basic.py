from .api_common import *
from sympy import Add, Wild, exp, sin, cos, sqrt, log, atan, asin, simplify


def _lx(obj):
    return latex(obj).replace(r"\log", r"\ln")


def _step(title, latex_text):
    return {"title": title, "latex": latex_text}


def _match(expr, target):
    try:
        return simplify(expr - target) == 0
    except Exception:
        return False


def _finalize(anti):
    return anti


def build_basic_integral_case(expr, var):
    """
    Return:
        {"steps": [...], "antiderivative": sympy_expr}
    or None if no basic case matches.
    """
    expanded = expr.expand()

    # 1) x^n
    if expr.is_Pow and expr.base == var and expr.exp != -1 and not expr.exp.has(var):
        n = expr.exp
        anti = var ** (n + 1) / (n + 1)
        steps = [
            _step(
                "Recognize the Pattern",
                rf"\text{{The integrand is a power of }} {latex(var)}\text{{: }} \int {latex(var)}^{{{latex(n)}}}\,d{latex(var)}",
            ),
            _step(
                "Recall the Power Rule",
                rf"\int x^n\,dx = \frac{{x^{{n+1}}}}{{n+1}} + C,\quad n\neq -1",
            ),
            _step("Add One to the Exponent", rf"{latex(n)} + 1 = {latex(n + 1)}"),
            _step(
                "Divide by the New Exponent",
                rf"\int {latex(var)}^{{{latex(n)}}}\,d{latex(var)} = \frac{{{latex(var)}^{{{latex(n + 1)}}}}}{{{latex(n + 1)}}}",
            ),
        ]
        return {"steps": steps, "antiderivative": _finalize(anti)}

    # 2) e^x
    if _match(expr, exp(var)):
        anti = exp(var)
        steps = [
            _step(
                "Recognize the Standard Exponential Form",
                rf"\int e^{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "Use the Basic Rule",
                r"\frac{d}{dx}(e^x)=e^x\text{, so } \int e^x\,dx=e^x+C",
            ),
            _step(
                "Write the Antiderivative",
                rf"\int e^{{{latex(var)}}}\,d{latex(var)} = e^{{{latex(var)}}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 3) sin x
    if _match(expr, sin(var)):
        anti = -cos(var)
        steps = [
            _step(
                "Recognize the Trigonometric Form",
                rf"\int \sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Recall the Derivative Pair",
                r"\frac{d}{dx}(\cos x)=-\sin x\text{, so } \frac{d}{dx}(-\cos x)=\sin x",
            ),
            _step(
                "Write the Antiderivative",
                rf"\int \sin({latex(var)})\,d{latex(var)} = -\cos({latex(var)})",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 4) cos x
    if _match(expr, cos(var)):
        anti = sin(var)
        steps = [
            _step(
                "Recognize the Trigonometric Form",
                rf"\int \cos({latex(var)})\,d{latex(var)}",
            ),
            _step("Recall the Derivative Pair", r"\frac{d}{dx}(\sin x)=\cos x"),
            _step(
                "Write the Antiderivative",
                rf"\int \cos({latex(var)})\,d{latex(var)} = \sin({latex(var)})",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 5) 1/x
    if _match(expr, 1 / var):
        anti = log(var)
        steps = [
            _step(
                "Recognize the Special Power Exception",
                rf"\int \frac{{1}}{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "Explain Why the Ordinary Power Rule Does Not Apply",
                r"\text{If we used }n=-1\text{ in }\frac{x^{n+1}}{n+1}\text{, the denominator would be }0\text{.}",
            ),
            _step("Use the Logarithm Rule", r"\int \frac{1}{x}\,dx = \ln|x| + C"),
            _step(
                "Write the Antiderivative",
                rf"\int \frac{{1}}{{{latex(var)}}}\,d{latex(var)} = \ln|{latex(var)}|",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 6) a^x
    if (
        expr.is_Pow
        and expr.exp == var
        and not expr.base.has(var)
        and expr.base != exp(1)
    ):
        a = expr.base
        anti = expr / log(a)
        steps = [
            _step(
                "Recognize the General Exponential Form",
                rf"\int {latex(a)}^{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "Recall the Derivative Rule",
                rf"\frac{{d}}{{d{latex(var)}}}\left({latex(a)}^{{{latex(var)}}}\right) = {latex(a)}^{{{latex(var)}}}\ln({latex(a)})",
            ),
            _step(
                "Undo the Extra Factor",
                rf"\text{{To cancel }}\ln({latex(a)})\text{{, divide by }}\ln({latex(a)})",
            ),
            _step(
                "Write the Antiderivative",
                rf"\int {latex(a)}^{{{latex(var)}}}\,d{latex(var)} = \frac{{{latex(a)}^{{{latex(var)}}}}}{{\ln({latex(a)})}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 7) 1/(1+x^2)
    if _match(expr, 1 / (1 + var**2)):
        anti = atan(var)
        steps = [
            _step(
                "Recognize the Arctangent Pattern",
                rf"\int \frac{{1}}{{1+{latex(var)}^2}}\,d{latex(var)}",
            ),
            _step(
                "Recall the Derivative Pair", r"\frac{d}{dx}(\arctan x)=\frac{1}{1+x^2}"
            ),
            _step(
                "Write the Antiderivative",
                rf"\int \frac{{1}}{{1+{latex(var)}^2}}\,d{latex(var)} = \arctan({latex(var)})",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 8) 1/sqrt(1-x^2)
    if _match(expr, 1 / sqrt(1 - var**2)):
        anti = asin(var)
        steps = [
            _step(
                "Recognize the Arcsine Pattern",
                rf"\int \frac{{1}}{{\sqrt{{1-{latex(var)}^2}}}}\,d{latex(var)}",
            ),
            _step(
                "Recall the Derivative Pair",
                r"\frac{d}{dx}(\arcsin x)=\frac{1}{\sqrt{1-x^2}}",
            ),
            _step(
                "Write the Antiderivative",
                rf"\int \frac{{1}}{{\sqrt{{1-{latex(var)}^2}}}}\,d{latex(var)} = \arcsin({latex(var)})",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 9) polynomial / expanded sum
    if expanded.is_polynomial(var):
        terms = Add.make_args(expanded)
        if len(terms) > 1:
            integrated_terms = []
            term_steps = [
                _step(
                    "Recognize a Polynomial",
                    rf"\text{{A polynomial can be integrated term by term.}}",
                ),
                _step(
                    "Use the Sum Rule",
                    r"\int (f(x)+g(x)+h(x))\,dx = \int f(x)\,dx + \int g(x)\,dx + \int h(x)\,dx",
                ),
            ]
            for idx, term in enumerate(terms, start=1):
                coeff, rest = term.as_coeff_Mul()
                if rest == 1:
                    anti_term = coeff * var
                    explain = rf"\int {latex(term)}\,d{latex(var)} = {latex(coeff)}\int 1\,d{latex(var)} = {latex(coeff)}{latex(var)}"
                elif rest == var:
                    anti_term = coeff * var**2 / 2
                    explain = rf"\int {latex(term)}\,d{latex(var)} = {latex(coeff)}\int {latex(var)}\,d{latex(var)} = {latex(coeff)}\cdot \frac{{{latex(var)}^2}}{{2}}"
                elif (
                    rest.is_Pow
                    and rest.base == var
                    and not rest.exp.has(var)
                    and rest.exp != -1
                ):
                    anti_term = coeff * var ** (rest.exp + 1) / (rest.exp + 1)
                    explain = rf"\int {latex(term)}\,d{latex(var)} = {latex(coeff)}\int {latex(var)}^{{{latex(rest.exp)}}}\,d{latex(var)} = {latex(coeff)}\cdot \frac{{{latex(var)}^{{{latex(rest.exp + 1)}}}}}{{{latex(rest.exp + 1)}}}"
                else:
                    integrated_terms = None
                    break
                integrated_terms.append(anti_term)
                term_steps.append(_step(f"Integrate Term {idx}", explain))

            if integrated_terms is not None:
                anti = sum(integrated_terms)
                term_steps.append(
                    _step("Combine All Integrated Terms", rf"{_lx(anti)}")
                )
                return {"steps": term_steps, "antiderivative": anti}

    return None
