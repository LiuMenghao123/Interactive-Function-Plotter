from .api_common import *
from sympy import Wild, exp, sin, cos, tan, sec, sqrt, log, atan, asin, simplify, oo


def _lx(obj):
    return latex(obj).replace(r"\log", r"\ln")


def _step(title, latex_text):
    return {"title": title, "latex": latex_text}


def _match(expr, target):
    try:
        return simplify(expr - target) == 0
    except Exception:
        return False


def build_college_integral_case(expr, var):
    A = Wild("A", exclude=[var])
    N = Wild("N", exclude=[var])

    # x*e^x
    if _match(expr, var * exp(var)):
        anti = exp(var) * (var - 1)
        steps = [
            _step(
                "Choose Integration by Parts",
                rf"\int {latex(var)}e^{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "Pick u and dv",
                rf"u={latex(var)},\quad dv=e^{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "Differentiate and Integrate the Parts",
                rf"du=d{latex(var)},\quad v=e^{{{latex(var)}}}",
            ),
            _step("Apply the Formula", rf"\int u\,dv = uv - \int v\,du"),
            _step(
                "Substitute into the Formula",
                rf"\int {latex(var)}e^{{{latex(var)}}}\,d{latex(var)} = {latex(var)}e^{{{latex(var)}}} - \int e^{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "Integrate the Remaining Simple Integral",
                rf"{latex(var)}e^{{{latex(var)}}} - e^{{{latex(var)}}}",
            ),
            _step(
                "Factor the Common Term",
                rf"e^{{{latex(var)}}}\left({latex(var)}-1\right)",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # x*sin x
    if _match(expr, var * sin(var)):
        anti = -var * cos(var) + sin(var)
        steps = [
            _step(
                "Choose Integration by Parts",
                rf"\int {latex(var)}\sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Pick u and dv",
                rf"u={latex(var)},\quad dv=\sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Differentiate and Integrate the Parts",
                rf"du=d{latex(var)},\quad v=-\cos({latex(var)})",
            ),
            _step("Apply the Formula", rf"\int u\,dv = uv - \int v\,du"),
            _step(
                "Substitute the Chosen Parts",
                rf"\int {latex(var)}\sin({latex(var)})\,d{latex(var)} = -{latex(var)}\cos({latex(var)}) + \int \cos({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Integrate the Remaining Term",
                rf"-{latex(var)}\cos({latex(var)}) + \sin({latex(var)})",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # x^2*sin x
    if _match(expr, var**2 * sin(var)):
        anti = -(var**2) * cos(var) + 2 * var * sin(var) + 2 * cos(var)
        steps = [
            _step(
                "Use Integration by Parts for the First Time",
                rf"\int {latex(var)}^2\sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Pick u and dv",
                rf"u={latex(var)}^2,\quad dv=\sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Find du and v",
                rf"du=2{latex(var)}\,d{latex(var)},\quad v=-\cos({latex(var)})",
            ),
            _step(
                "Apply Integration by Parts",
                rf"\int {latex(var)}^2\sin({latex(var)})\,d{latex(var)} = -{latex(var)}^2\cos({latex(var)}) + 2\int {latex(var)}\cos({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "The Remaining Integral Still Needs Parts",
                rf"\int {latex(var)}\cos({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Pick New u and dv",
                rf"u={latex(var)},\quad dv=\cos({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Find du and v Again", rf"du=d{latex(var)},\quad v=\sin({latex(var)})"
            ),
            _step(
                "Apply Parts a Second Time",
                rf"\int {latex(var)}\cos({latex(var)})\,d{latex(var)} = {latex(var)}\sin({latex(var)}) - \int \sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Integrate the Remaining Sine Term",
                rf"\int {latex(var)}\cos({latex(var)})\,d{latex(var)} = {latex(var)}\sin({latex(var)}) + \cos({latex(var)})",
            ),
            _step(
                "Substitute Back into the First Result",
                rf"-{latex(var)}^2\cos({latex(var)}) + 2\left({latex(var)}\sin({latex(var)}) + \cos({latex(var)})\right)",
            ),
            _step(
                "Expand the Final Expression",
                rf"-{latex(var)}^2\cos({latex(var)}) + 2{latex(var)}\sin({latex(var)}) + 2\cos({latex(var)})",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # ln x
    if _match(expr, log(var)):
        anti = var * log(var) - var
        steps = [
            _step(
                "Use Integration by Parts", rf"\int \ln({latex(var)})\,d{latex(var)}"
            ),
            _step(
                "Rewrite the Integral", rf"\int \ln({latex(var)})\cdot 1\,d{latex(var)}"
            ),
            _step("Choose u and dv", rf"u=\ln({latex(var)}),\quad dv=d{latex(var)}"),
            _step(
                "Find du and v",
                rf"du=\frac{{1}}{{{latex(var)}}}\,d{latex(var)},\quad v={latex(var)}",
            ),
            _step(
                "Apply the Formula",
                rf"\int \ln({latex(var)})\,d{latex(var)} = {latex(var)}\ln({latex(var)}) - \int {latex(var)}\cdot \frac{{1}}{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "Simplify the Remaining Integral",
                rf"{latex(var)}\ln({latex(var)}) - \int 1\,d{latex(var)}",
            ),
            _step("Integrate 1", rf"{latex(var)}\ln({latex(var)}) - {latex(var)}"),
        ]
        return {"steps": steps, "antiderivative": anti}

    # sin^2 x
    if _match(expr, sin(var) ** 2):
        anti = var / 2 - sin(2 * var) / 4
        steps = [
            _step(
                "Use the Power-Reduction Formula",
                rf"\sin^2({latex(var)}) = \frac{{1-\cos(2{latex(var)})}}{{2}}",
            ),
            _step(
                "Rewrite the Integral",
                rf"\int \sin^2({latex(var)})\,d{latex(var)} = \int \frac{{1-\cos(2{latex(var)})}}{{2}}\,d{latex(var)}",
            ),
            _step(
                "Split the Constant Factor",
                rf"= \frac{{1}}{{2}}\int 1\,d{latex(var)} - \frac{{1}}{{2}}\int \cos(2{latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Integrate Each Part",
                rf"= \frac{{{latex(var)}}}{{2}} - \frac{{1}}{{2}}\cdot \frac{{\sin(2{latex(var)})}}{{2}}",
            ),
            _step(
                "Simplify",
                rf"= \frac{{{latex(var)}}}{{2}} - \frac{{\sin(2{latex(var)})}}{{4}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # cos^2 x
    if _match(expr, cos(var) ** 2):
        anti = var / 2 + sin(2 * var) / 4
        steps = [
            _step(
                "Use the Power-Reduction Formula",
                rf"\cos^2({latex(var)}) = \frac{{1+\cos(2{latex(var)})}}{{2}}",
            ),
            _step(
                "Rewrite the Integral",
                rf"\int \cos^2({latex(var)})\,d{latex(var)} = \int \frac{{1+\cos(2{latex(var)})}}{{2}}\,d{latex(var)}",
            ),
            _step(
                "Split the Constant Factor",
                rf"= \frac{{1}}{{2}}\int 1\,d{latex(var)} + \frac{{1}}{{2}}\int \cos(2{latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Integrate Each Part",
                rf"= \frac{{{latex(var)}}}{{2}} + \frac{{1}}{{2}}\cdot \frac{{\sin(2{latex(var)})}}{{2}}",
            ),
            _step(
                "Simplify",
                rf"= \frac{{{latex(var)}}}{{2}} + \frac{{\sin(2{latex(var)})}}{{4}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 1/(x^2-a^2)
    m = expr.match(1 / (var**2 - A**2))
    if m:
        a = m[A]
        anti = log(var - a) / (2 * a) - log(var + a) / (2 * a)
        steps = [
            _step(
                "Recognize a Difference of Squares",
                rf"{latex(var)}^2 - {latex(a)}^2 = ({latex(var)}-{latex(a)})({latex(var)}+{latex(a)})",
            ),
            _step(
                "Set Up Partial Fractions",
                rf"\frac{{1}}{{{latex(var)}^2-{latex(a)}^2}} = \frac{{A}}{{{latex(var)}-{latex(a)}}} + \frac{{B}}{{{latex(var)}+{latex(a)}}}",
            ),
            _step(
                "Use the Standard Decomposition",
                rf"\frac{{1}}{{{latex(var)}^2-{latex(a)}^2}} = \frac{{1}}{{2{latex(a)}}}\left(\frac{{1}}{{{latex(var)}-{latex(a)}}} - \frac{{1}}{{{latex(var)}+{latex(a)}}}\right)",
            ),
            _step(
                "Integrate Term by Term",
                rf"\int \frac{{1}}{{{latex(var)}^2-{latex(a)}^2}}\,d{latex(var)} = \frac{{1}}{{2{latex(a)}}}\int \frac{{1}}{{{latex(var)}-{latex(a)}}}\,d{latex(var)} - \frac{{1}}{{2{latex(a)}}}\int \frac{{1}}{{{latex(var)}+{latex(a)}}}\,d{latex(var)}",
            ),
            _step(
                "Use the Logarithm Rule on Each Term",
                rf"= \frac{{1}}{{2{latex(a)}}}\ln|{latex(var)}-{latex(a)}| - \frac{{1}}{{2{latex(a)}}}\ln|{latex(var)}+{latex(a)}|",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 1/(x^2+a^2)
    m = expr.match(1 / (var**2 + A**2))
    if m:
        a = m[A]
        anti = atan(var / a) / a
        steps = [
            _step(
                "Recognize the Arctangent-Type Denominator",
                rf"\int \frac{{1}}{{{latex(var)}^2+{latex(a)}^2}}\,d{latex(var)}",
            ),
            _step(
                "Factor Out a^2 from the Denominator",
                rf"{latex(var)}^2+{latex(a)}^2 = {latex(a)}^2\left(1+\left(\frac{{{latex(var)}}}{{{latex(a)}}}\right)^2\right)",
            ),
            _step(
                "Rewrite the Integrand",
                rf"\frac{{1}}{{{latex(var)}^2+{latex(a)}^2}} = \frac{{1}}{{{latex(a)}^2}}\cdot \frac{{1}}{{1+\left(\frac{{{latex(var)}}}{{{latex(a)}}}\right)^2}}",
            ),
            _step(
                "Use the Standard Formula",
                rf"\int \frac{{1}}{{x^2+a^2}}\,dx = \frac{{1}}{{a}}\arctan\left(\frac{{x}}{{a}}\right)+C",
            ),
            _step(
                "Write the Antiderivative",
                rf"\int \frac{{1}}{{{latex(var)}^2+{latex(a)}^2}}\,d{latex(var)} = \frac{{1}}{{{latex(a)}}}\arctan\left(\frac{{{latex(var)}}}{{{latex(a)}}}\right)",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # e^x sin x
    if _match(expr, exp(var) * sin(var)):
        anti = exp(var) * (sin(var) - cos(var)) / 2
        steps = [
            _step(
                "Recognize a Cyclic Integration-by-Parts Problem",
                rf"\int e^{{{latex(var)}}}\sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Name the Integral",
                rf"I = \int e^{{{latex(var)}}}\sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Integrate by Parts Once",
                rf"I = -e^{{{latex(var)}}}\cos({latex(var)}) + \int e^{{{latex(var)}}}\cos({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Integrate the New Integral by Parts Again",
                rf"\int e^{{{latex(var)}}}\cos({latex(var)})\,d{latex(var)} = e^{{{latex(var)}}}\sin({latex(var)}) - \int e^{{{latex(var)}}}\sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Substitute Back into I",
                rf"I = -e^{{{latex(var)}}}\cos({latex(var)}) + e^{{{latex(var)}}}\sin({latex(var)}) - I",
            ),
            _step(
                "Move the I Term to the Left",
                rf"2I = e^{{{latex(var)}}}\left(\sin({latex(var)})-\cos({latex(var)})\right)",
            ),
            _step(
                "Divide by 2",
                rf"I = \frac{{e^{{{latex(var)}}}\left(\sin({latex(var)})-\cos({latex(var)})\right)}}{{2}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # tan x
    if _match(expr, tan(var)):
        anti = -log(cos(var))
        steps = [
            _step(
                "Rewrite Tangent as a Quotient",
                rf"\tan({latex(var)}) = \frac{{\sin({latex(var)})}}{{\cos({latex(var)})}}",
            ),
            _step("Choose a Substitution", rf"u=\cos({latex(var)})"),
            _step(
                "Differentiate the Substitution",
                rf"du=-\sin({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Rewrite the Integral in u",
                rf"\int \tan({latex(var)})\,d{latex(var)} = -\int \frac{{1}}{{u}}\,du",
            ),
            _step("Integrate the Logarithm Form", rf"= -\ln|u|"),
            _step("Substitute Back", rf"= -\ln|\cos({latex(var)})|"),
        ]
        return {"steps": steps, "antiderivative": anti}

    # x/(x^2+1)
    if _match(expr, var / (var**2 + 1)):
        anti = log(var**2 + 1) / 2
        steps = [
            _step(
                "Recognize a Derivative in the Numerator",
                rf"\frac{{d}}{{d{latex(var)}}}({latex(var)}^2+1)=2{latex(var)}",
            ),
            _step("Choose a Substitution", rf"u={latex(var)}^2+1"),
            _step("Differentiate", rf"du=2{latex(var)}\,d{latex(var)}"),
            _step(
                "Solve for the Needed Part",
                rf"{latex(var)}\,d{latex(var)}=\frac{{1}}{{2}}du",
            ),
            _step(
                "Rewrite the Integral",
                rf"\int \frac{{{latex(var)}}}{{{latex(var)}^2+1}}\,d{latex(var)} = \frac{{1}}{{2}}\int \frac{{1}}{{u}}\,du",
            ),
            _step("Integrate", rf"= \frac{{1}}{{2}}\ln|u|"),
            _step("Substitute Back", rf"= \frac{{1}}{{2}}\ln({latex(var)}^2+1)"),
        ]
        return {"steps": steps, "antiderivative": anti}

    # sqrt(a^2-x^2)
    m = expr.match(sqrt(A**2 - var**2))
    if m:
        a = m[A]
        anti = var * sqrt(a**2 - var**2) / 2 + a**2 * asin(var / a) / 2
        steps = [
            _step(
                "Recognize the Form",
                rf"\sqrt{{{latex(a)}^2-{latex(var)}^2}}\text{{ suggests the substitution }}{latex(var)}={latex(a)}\sin\theta",
            ),
            _step(
                "Use Trigonometric Substitution",
                rf"{latex(var)}={latex(a)}\sin\theta,\quad d{latex(var)}={latex(a)}\cos\theta\,d\theta",
            ),
            _step(
                "Simplify the Square Root",
                rf"\sqrt{{{latex(a)}^2-{latex(var)}^2}} = \sqrt{{{latex(a)}^2(1-\sin^2\theta)}} = {latex(a)}\cos\theta",
            ),
            _step(
                "Rewrite the Integral",
                rf"\int \sqrt{{{latex(a)}^2-{latex(var)}^2}}\,d{latex(var)} = {latex(a)}^2\int \cos^2\theta\,d\theta",
            ),
            _step(
                "Use the Half-Angle Formula",
                rf"\cos^2\theta = \frac{{1+\cos(2\theta)}}{{2}}",
            ),
            _step(
                "Integrate in \theta",
                rf"{latex(a)}^2\int \cos^2\theta\,d\theta = \frac{{{latex(a)}^2}}{{2}}\theta + \frac{{{latex(a)}^2}}{{4}}\sin(2\theta)",
            ),
            _step(
                "Convert Back to x",
                rf"\theta=\arcsin\left(\frac{{{latex(var)}}}{{{latex(a)}}}\right),\quad \sin(2\theta)=2\sin\theta\cos\theta = \frac{{2{latex(var)}\sqrt{{{latex(a)}^2-{latex(var)}^2}}}}{{{latex(a)}^2}}",
            ),
            _step(
                "Simplify the Final Expression",
                rf"\frac{{{latex(var)}\sqrt{{{latex(a)}^2-{latex(var)}^2}}}}{{2}} + \frac{{{latex(a)}^2}}{{2}}\arcsin\left(\frac{{{latex(var)}}}{{{latex(a)}}}\right)",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 1/sqrt(x^2+a^2)
    m = expr.match(1 / sqrt(var**2 + A**2))
    if m:
        a = m[A]
        anti = log(var + sqrt(var**2 + a**2))
        steps = [
            _step(
                "Recognize the Form",
                rf"\frac{{1}}{{\sqrt{{{latex(var)}^2+{latex(a)}^2}}}}\text{{ suggests }}{latex(var)}={latex(a)}\tan\theta",
            ),
            _step(
                "Use Trigonometric Substitution",
                rf"{latex(var)}={latex(a)}\tan\theta,\quad d{latex(var)}={latex(a)}\sec^2\theta\,d\theta",
            ),
            _step(
                "Simplify the Square Root",
                rf"\sqrt{{{latex(var)}^2+{latex(a)}^2}} = \sqrt{{{latex(a)}^2\tan^2\theta+{latex(a)}^2}} = {latex(a)}\sec\theta",
            ),
            _step(
                "Rewrite the Integral",
                rf"\int \frac{{1}}{{\sqrt{{{latex(var)}^2+{latex(a)}^2}}}}\,d{latex(var)} = \int \sec\theta\,d\theta",
            ),
            _step(
                "Use the Standard Secant Integral",
                rf"\int \sec\theta\,d\theta = \ln|\sec\theta+\tan\theta|",
            ),
            _step(
                "Convert Back to x",
                rf"\tan\theta=\frac{{{latex(var)}}}{{{latex(a)}}},\quad \sec\theta=\frac{{\sqrt{{{latex(var)}^2+{latex(a)}^2}}}}{{{latex(a)}}}",
            ),
            _step(
                "Simplify the Logarithm",
                rf"\ln\left| \frac{{\sqrt{{{latex(var)}^2+{latex(a)}^2}}+{latex(var)}}}{{{latex(a)}}}\right| = \ln|{latex(var)}+\sqrt{{{latex(var)}^2+{latex(a)}^2}}| + C",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # x^2 e^x
    if _match(expr, var**2 * exp(var)):
        anti = exp(var) * (var**2 - 2 * var + 2)
        steps = [
            _step(
                "Use Integration by Parts Repeatedly",
                rf"\int {latex(var)}^2 e^{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "First Choice",
                rf"u={latex(var)}^2,\quad dv=e^{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "First Derivative and Integral",
                rf"du=2{latex(var)}\,d{latex(var)},\quad v=e^{{{latex(var)}}}",
            ),
            _step(
                "Apply Parts the First Time",
                rf"\int {latex(var)}^2 e^{{{latex(var)}}}\,d{latex(var)} = {latex(var)}^2 e^{{{latex(var)}}} - 2\int {latex(var)}e^{{{latex(var)}}}\,d{latex(var)}",
            ),
            _step(
                "Integrate the Remaining Integral by Parts Again",
                rf"\int {latex(var)}e^{{{latex(var)}}}\,d{latex(var)} = e^{{{latex(var)}}}({latex(var)}-1)",
            ),
            _step(
                "Substitute That Result Back",
                rf"{latex(var)}^2 e^{{{latex(var)}}} - 2e^{{{latex(var)}}}({latex(var)}-1)",
            ),
            _step(
                "Factor e^x and Simplify",
                rf"e^{{{latex(var)}}}\left({latex(var)}^2 - 2{latex(var)} + 2\right)",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # arctan x
    if _match(expr, atan(var)):
        anti = var * atan(var) - log(var**2 + 1) / 2
        steps = [
            _step(
                "Use Integration by Parts",
                rf"\int \arctan({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Rewrite the Integral",
                rf"\int \arctan({latex(var)})\cdot 1\,d{latex(var)}",
            ),
            _step(
                "Choose u and dv", rf"u=\arctan({latex(var)}),\quad dv=d{latex(var)}"
            ),
            _step(
                "Find du and v",
                rf"du=\frac{{1}}{{1+{latex(var)}^2}}\,d{latex(var)},\quad v={latex(var)}",
            ),
            _step(
                "Apply the Formula",
                rf"\int \arctan({latex(var)})\,d{latex(var)} = {latex(var)}\arctan({latex(var)}) - \int \frac{{{latex(var)}}}{{1+{latex(var)}^2}}\,d{latex(var)}",
            ),
            _step(
                "Use u-Substitution on the Remaining Integral",
                rf"\int \frac{{{latex(var)}}}{{1+{latex(var)}^2}}\,d{latex(var)} = \frac{{1}}{{2}}\ln(1+{latex(var)}^2)",
            ),
            _step(
                "Write the Final Result",
                rf"{latex(var)}\arctan({latex(var)}) - \frac{{1}}{{2}}\ln(1+{latex(var)}^2)",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # 1/(x(x+1)^2)
    if _match(expr, 1 / (var * (var + 1) ** 2)):
        anti = log(var) - log(var + 1) + 1 / (var + 1)
        steps = [
            _step(
                "Use Partial Fractions",
                rf"\frac{{1}}{{{latex(var)}({latex(var)}+1)^2}} = \frac{{A}}{{{latex(var)}}} + \frac{{B}}{{{latex(var)}+1}} + \frac{{C}}{{({latex(var)}+1)^2}}",
            ),
            _step(
                "Clear the Denominator",
                rf"1 = A({latex(var)}+1)^2 + B{latex(var)}({latex(var)}+1) + C{latex(var)}",
            ),
            _step("Compare Coefficients", r"A=1,\quad B=-1,\quad C=-1"),
            _step(
                "Write the Decomposition",
                rf"\frac{{1}}{{{latex(var)}({latex(var)}+1)^2}} = \frac{{1}}{{{latex(var)}}} - \frac{{1}}{{{latex(var)}+1}} - \frac{{1}}{{({latex(var)}+1)^2}}",
            ),
            _step(
                "Integrate Term by Term",
                rf"\int \frac{{1}}{{{latex(var)}}}\,d{latex(var)} - \int \frac{{1}}{{{latex(var)}+1}}\,d{latex(var)} - \int ({latex(var)}+1)^{{-2}}\,d{latex(var)}",
            ),
            _step(
                "Use Logarithm and Power Rules",
                rf"\ln|{latex(var)}| - \ln|{latex(var)}+1| + \frac{{1}}{{{latex(var)}+1}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # sin^4 x
    if _match(expr, sin(var) ** 4):
        anti = 3 * var / 8 - sin(2 * var) / 4 + sin(4 * var) / 32
        steps = [
            _step(
                "Lower the Power",
                rf"\sin^4({latex(var)}) = \left(\sin^2({latex(var)})\right)^2",
            ),
            _step(
                "Use the Half-Angle Formula Once",
                rf"\sin^2({latex(var)}) = \frac{{1-\cos(2{latex(var)})}}{{2}}",
            ),
            _step(
                "Square the Result",
                rf"\sin^4({latex(var)}) = \frac{{(1-\cos(2{latex(var)}))^2}}{{4}}",
            ),
            _step(
                "Expand",
                rf"= \frac{{1 - 2\cos(2{latex(var)}) + \cos^2(2{latex(var)})}}{{4}}",
            ),
            _step(
                "Reduce the Remaining Cosine Square",
                rf"\cos^2(2{latex(var)}) = \frac{{1+\cos(4{latex(var)})}}{{2}}",
            ),
            _step(
                "Substitute and Simplify",
                rf"\sin^4({latex(var)}) = \frac{{3}}{{8}} - \frac{{1}}{{2}}\cos(2{latex(var)}) + \frac{{1}}{{8}}\cos(4{latex(var)})",
            ),
            _step(
                "Integrate Term by Term",
                rf"\int \sin^4({latex(var)})\,d{latex(var)} = \frac{{3{latex(var)}}}{{8}} - \frac{{\sin(2{latex(var)})}}{{4}} + \frac{{\sin(4{latex(var)})}}{{32}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # sec x
    if _match(expr, sec(var)):
        anti = log(sec(var) + tan(var))
        steps = [
            _step("Use the Standard Trick", rf"\int \sec({latex(var)})\,d{latex(var)}"),
            _step(
                "Multiply by a Clever Form of 1",
                rf"\int \sec({latex(var)})\cdot \frac{{\sec({latex(var)})+\tan({latex(var)})}}{{\sec({latex(var)})+\tan({latex(var)})}}\,d{latex(var)}",
            ),
            _step(
                "Rewrite the Numerator",
                rf"\int \frac{{\sec^2({latex(var)})+\sec({latex(var)})\tan({latex(var)})}}{{\sec({latex(var)})+\tan({latex(var)})}}\,d{latex(var)}",
            ),
            _step(
                "Use the Substitution",
                rf"u=\sec({latex(var)})+\tan({latex(var)}),\quad du=\left(\sec({latex(var)})\tan({latex(var)})+\sec^2({latex(var)})\right)d{latex(var)}",
            ),
            _step("Rewrite in u", rf"\int \frac{{1}}{{u}}\,du"),
            _step("Integrate", rf"\ln|u|"),
            _step("Substitute Back", rf"\ln|\sec({latex(var)})+\tan({latex(var)})|"),
        ]
        return {"steps": steps, "antiderivative": anti}

    # sqrt(x^2-a^2)
    m = expr.match(sqrt(var**2 - A**2))
    if m:
        a = m[A]
        anti = var * sqrt(var**2 - a**2) / 2 - a**2 * log(var + sqrt(var**2 - a**2)) / 2
        steps = [
            _step(
                "Recognize the Form",
                rf"\sqrt{{{latex(var)}^2-{latex(a)}^2}}\text{{ suggests }}{latex(var)}={latex(a)}\sec\theta",
            ),
            _step(
                "Use Trigonometric Substitution",
                rf"{latex(var)}={latex(a)}\sec\theta,\quad d{latex(var)}={latex(a)}\sec\theta\tan\theta\,d\theta",
            ),
            _step(
                "Simplify the Square Root",
                rf"\sqrt{{{latex(var)}^2-{latex(a)}^2}} = \sqrt{{{latex(a)}^2\sec^2\theta-{latex(a)}^2}} = {latex(a)}\tan\theta",
            ),
            _step(
                "Rewrite the Integral",
                rf"\int \sqrt{{{latex(var)}^2-{latex(a)}^2}}\,d{latex(var)} = {latex(a)}^2\int \sec\theta\tan^2\theta\,d\theta",
            ),
            _step(
                "Use \tan^2\theta=\sec^2\theta-1",
                rf"{latex(a)}^2\int (\sec^3\theta-\sec\theta)\,d\theta",
            ),
            _step(
                "Integrate the Standard Secant Forms",
                rf"= \frac{{{latex(a)}^2}}{{2}}\sec\theta\tan\theta - \frac{{{latex(a)}^2}}{{2}}\ln|\sec\theta+\tan\theta|",
            ),
            _step(
                "Convert Back to x",
                rf"\sec\theta=\frac{{{latex(var)}}}{{{latex(a)}}},\quad \tan\theta=\frac{{\sqrt{{{latex(var)}^2-{latex(a)}^2}}}}{{{latex(a)}}}",
            ),
            _step(
                "Simplify",
                rf"\frac{{{latex(var)}\sqrt{{{latex(var)}^2-{latex(a)}^2}}}}{{2}} - \frac{{{latex(a)}^2}}{{2}}\ln|{latex(var)}+\sqrt{{{latex(var)}^2-{latex(a)}^2}}|",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # x^3/sqrt(1-x^2)
    if _match(expr, var**3 / sqrt(1 - var**2)):
        anti = -sqrt(1 - var**2) + (1 - var**2) ** (3 / 2) / 3
        steps = [
            _step(
                "Use Trigonometric Substitution",
                rf"{latex(var)}=\sin\theta,\quad d{latex(var)}=\cos\theta\,d\theta",
            ),
            _step(
                "Simplify the Square Root",
                rf"\sqrt{{1-{latex(var)}^2}}=\sqrt{{1-\sin^2\theta}}=\cos\theta",
            ),
            _step(
                "Rewrite the Integral",
                rf"\int \frac{{{latex(var)}^3}}{{\sqrt{{1-{latex(var)}^2}}}}\,d{latex(var)} = \int \sin^3\theta\,d\theta",
            ),
            _step("Rewrite \sin^3\theta", r"\sin^3\theta = \sin\theta(1-\cos^2\theta)"),
            _step("Use u=\cos\theta", r"u=\cos\theta,\quad du=-\sin\theta\,d\theta"),
            _step(
                "Integrate in u",
                r"\int \sin\theta(1-\cos^2\theta)\,d\theta = -\int (1-u^2)\,du = -u + \frac{u^3}{3}",
            ),
            _step("Substitute Back", rf"= -\cos\theta + \frac{{\cos^3\theta}}{{3}}"),
            _step(
                "Return to x",
                rf"= -\sqrt{{1-{latex(var)}^2}} + \frac{{(1-{latex(var)}^2)^{{3/2}}}}{{3}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # ln^2 x
    if _match(expr, log(var) ** 2):
        anti = var * log(var) ** 2 - 2 * var * log(var) + 2 * var
        steps = [
            _step(
                "Use Integration by Parts", rf"\int \ln^2({latex(var)})\,d{latex(var)}"
            ),
            _step("Choose u and dv", rf"u=\ln^2({latex(var)}),\quad dv=d{latex(var)}"),
            _step(
                "Find du and v",
                rf"du=\frac{{2\ln({latex(var)})}}{{{latex(var)}}}\,d{latex(var)},\quad v={latex(var)}",
            ),
            _step(
                "Apply the Formula",
                rf"\int \ln^2({latex(var)})\,d{latex(var)} = {latex(var)}\ln^2({latex(var)}) - 2\int \ln({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Use the Known Result for ∫ln(x)dx",
                rf"\int \ln({latex(var)})\,d{latex(var)} = {latex(var)}\ln({latex(var)}) - {latex(var)}",
            ),
            _step(
                "Substitute Back",
                rf"{latex(var)}\ln^2({latex(var)}) - 2\left({latex(var)}\ln({latex(var)}) - {latex(var)}\right)",
            ),
            _step(
                "Simplify",
                rf"{latex(var)}\ln^2({latex(var)}) - 2{latex(var)}\ln({latex(var)}) + 2{latex(var)}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # sin(ln x)
    if _match(expr, sin(log(var))):
        anti = var * (sin(log(var)) - cos(log(var))) / 2
        steps = [
            _step(
                "Use the Substitution t=\ln x in Your Thinking",
                rf"\int \sin(\ln({latex(var)}))\,d{latex(var)}",
            ),
            _step(
                "Apply Integration by Parts Once",
                rf"u=\sin(\ln({latex(var)})),\quad dv=d{latex(var)}",
            ),
            _step(
                "Find du and v",
                rf"du=\frac{{\cos(\ln({latex(var)}))}}{{{latex(var)}}}\,d{latex(var)},\quad v={latex(var)}",
            ),
            _step(
                "First Integration-by-Parts Result",
                rf"\int \sin(\ln({latex(var)}))\,d{latex(var)} = {latex(var)}\sin(\ln({latex(var)})) - \int \cos(\ln({latex(var)}))\,d{latex(var)}",
            ),
            _step(
                "Name the New Integral",
                rf"J=\int \cos(\ln({latex(var)}))\,d{latex(var)}",
            ),
            _step(
                "Integrate J by Parts",
                rf"J = {latex(var)}\cos(\ln({latex(var)})) + \int \sin(\ln({latex(var)}))\,d{latex(var)}",
            ),
            _step(
                "Substitute J Back",
                rf"I = {latex(var)}\sin(\ln({latex(var)})) - {latex(var)}\cos(\ln({latex(var)})) - I",
            ),
            _step(
                "Solve for I",
                rf"2I = {latex(var)}\left(\sin(\ln({latex(var)}))-\cos(\ln({latex(var)}))\right)",
            ),
            _step(
                "Divide by 2",
                rf"I = \frac{{{latex(var)}\left(\sin(\ln({latex(var)}))-\cos(\ln({latex(var)}))\right)}}{{2}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # x^n ln x
    m = expr.match(var**N * log(var))
    if m and m[N] != -1:
        n = m[N]
        anti = var ** (n + 1) * log(var) / (n + 1) - var ** (n + 1) / (n + 1) ** 2
        steps = [
            _step(
                "Choose Integration by Parts",
                rf"\int {latex(var)}^{{{latex(n)}}}\ln({latex(var)})\,d{latex(var)}",
            ),
            _step(
                "Pick u and dv",
                rf"u=\ln({latex(var)}),\quad dv={latex(var)}^{{{latex(n)}}}\,d{latex(var)}",
            ),
            _step(
                "Find du and v",
                rf"du=\frac{{1}}{{{latex(var)}}}\,d{latex(var)},\quad v=\frac{{{latex(var)}^{{{latex(n + 1)}}}}}{{{latex(n + 1)}}}",
            ),
            _step(
                "Apply the Formula",
                rf"\int {latex(var)}^{{{latex(n)}}}\ln({latex(var)})\,d{latex(var)} = \frac{{{latex(var)}^{{{latex(n + 1)}}}\ln({latex(var)})}}{{{latex(n + 1)}}} - \frac{{1}}{{{latex(n + 1)}}}\int {latex(var)}^{{{latex(n)}}}\,d{latex(var)}",
            ),
            _step(
                "Integrate the Remaining Power",
                rf"\int {latex(var)}^{{{latex(n)}}}\,d{latex(var)} = \frac{{{latex(var)}^{{{latex(n + 1)}}}}}{{{latex(n + 1)}}}",
            ),
            _step(
                "Substitute Back",
                rf"\frac{{{latex(var)}^{{{latex(n + 1)}}}\ln({latex(var)})}}{{{latex(n + 1)}}} - \frac{{{latex(var)}^{{{latex(n + 1)}}}}}{{({latex(n + 1)})^2}}",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    # (x^2+1)/(x^4+1)
    if _match(expr, (var**2 + 1) / (var**4 + 1)):
        anti = atan(var - 1 / var)
        steps = [
            _step(
                "Look for a Hidden Derivative Pattern",
                rf"\int \frac{{{latex(var)}^2+1}}{{{latex(var)}^4+1}}\,d{latex(var)}",
            ),
            _step(
                "Divide Top and Bottom by x^2",
                rf"\frac{{{latex(var)}^2+1}}{{{latex(var)}^4+1}} = \frac{{1+{latex(var)}^{{-2}}}}{{{latex(var)}^2+{latex(var)}^{{-2}}}}",
            ),
            _step(
                "Recognize the Combination x-1/x",
                rf"\left({latex(var)}-\frac{{1}}{{{latex(var)}}}\right)^2 = {latex(var)}^2 - 2 + \frac{{1}}{{{latex(var)}^2}}",
            ),
            _step(
                "Rewrite the Denominator",
                rf"{latex(var)}^2+\frac{{1}}{{{latex(var)}^2}} = \left({latex(var)}-\frac{{1}}{{{latex(var)}}}\right)^2 + 2",
            ),
            _step(
                "Choose the Substitution", rf"u={latex(var)}-\frac{{1}}{{{latex(var)}}}"
            ),
            _step(
                "Differentiate",
                rf"du=\left(1+\frac{{1}}{{{latex(var)}^2}}\right)d{latex(var)}",
            ),
            _step("Rewrite the Integral", rf"\int \frac{{du}}{{u^2+2}}"),
            _step(
                "Use the Arctangent Formula",
                rf"\int \frac{{du}}{{u^2+a^2}} = \frac{{1}}{{a}}\arctan\left(\frac{{u}}{{a}}\right) + C,\quad a=\sqrt{{2}}",
            ),
            _step(
                "Write the Antiderivative",
                rf"\frac{{1}}{{\sqrt{{2}}}}\arctan\left(\frac{{{latex(var)}-\frac{{1}}{{{latex(var)}}}}}{{\sqrt{{2}}}}\right)",
            ),
        ]
        # Match the prompt idea while still returning something explicit and correct:
        anti = atan((var - 1 / var) / sqrt(2)) / sqrt(2)
        return {"steps": steps, "antiderivative": anti}

    # 1/(sin x cos x)
    if _match(expr, 1 / (sin(var) * cos(var))):
        anti = log(tan(var))
        steps = [
            _step(
                "Rewrite with Double Angle",
                rf"\sin(2{latex(var)}) = 2\sin({latex(var)})\cos({latex(var)})",
            ),
            _step(
                "Rewrite the Integrand",
                rf"\frac{{1}}{{\sin({latex(var)})\cos({latex(var)})}} = \frac{{2}}{{\sin(2{latex(var)})}} = 2\csc(2{latex(var)})",
            ),
            _step(
                "Use the Standard Cosecant Integral",
                r"\int \csc u\,du = \ln|\csc u - \cot u| + C",
            ),
            _step(
                "Account for the Inner 2x",
                rf"\int 2\csc(2{latex(var)})\,d{latex(var)} = \int \csc(u)\,du \quad \text{{with }}u=2{latex(var)}",
            ),
            _step("Write the Result", rf"\ln|\csc(2{latex(var)})-\cot(2{latex(var)})|"),
            _step("Simplify to a Familiar Form", rf"= \ln|\tan({latex(var)})|"),
        ]
        return {"steps": steps, "antiderivative": anti}

    # (2x+3)/(x^2+3x+2)
    if _match(expr, (2 * var + 3) / (var**2 + 3 * var + 2)):
        anti = log(var**2 + 3 * var + 2)
        steps = [
            _step(
                "Compare Numerator and Denominator Derivative",
                rf"\frac{{d}}{{d{latex(var)}}}\left({latex(var)}^2+3{latex(var)}+2\right)=2{latex(var)}+3",
            ),
            _step(
                "Notice the Match",
                rf"\text{{The numerator is exactly the derivative of the denominator.}}",
            ),
            _step(
                "Use the Logarithm Rule",
                rf"\int \frac{{f'({latex(var)})}}{{f({latex(var)})}}\,d{latex(var)} = \ln|f({latex(var)})| + C",
            ),
            _step(
                "Apply the Rule",
                rf"\int \frac{{2{latex(var)}+3}}{{{latex(var)}^2+3{latex(var)}+2}}\,d{latex(var)} = \ln|{latex(var)}^2+3{latex(var)}+2|",
            ),
        ]
        return {"steps": steps, "antiderivative": anti}

    return None


def build_special_definite_case(expr, var, a, b):
    # \int_0^\infty e^{-x^2} dx
    if _match(expr, exp(-(var**2))) and simplify(a) == 0 and simplify(b - oo) == 0:
        steps = [
            _step(
                "Name the Integral",
                rf"I=\int_0^\infty e^{{-{latex(var)}^2}}\,d{latex(var)}",
            ),
            _step(
                "Square the Integral",
                r"I^2=\left(\int_0^\infty e^{-x^2}\,dx\right)\left(\int_0^\infty e^{-y^2}\,dy\right)",
            ),
            _step(
                "Turn It into a Double Integral",
                r"I^2=\int_0^\infty\int_0^\infty e^{-(x^2+y^2)}\,dx\,dy",
            ),
            _step(
                "Change to Polar Coordinates",
                r"x=r\cos\theta,\quad y=r\sin\theta,\quad dx\,dy = r\,dr\,d\theta",
            ),
            _step(
                "Use the First-Quadrant Bounds",
                r"0\le \theta \le \frac{\pi}{2},\quad 0\le r<\infty",
            ),
            _step(
                "Rewrite the Integral",
                r"I^2=\int_0^{\pi/2}\int_0^\infty e^{-r^2}r\,dr\,d\theta",
            ),
            _step(
                "Integrate with Respect to r",
                r"\int_0^\infty e^{-r^2}r\,dr = \frac{1}{2}",
            ),
            _step(
                "Integrate with Respect to \theta",
                r"I^2=\int_0^{\pi/2}\frac{1}{2}\,d\theta = \frac{\pi}{4}",
            ),
            _step(
                "Take the Positive Square Root",
                r"I=\sqrt{\frac{\pi}{4}}=\frac{\sqrt{\pi}}{2}",
            ),
        ]
        return {"steps": steps, "exact_latex": r"\frac{\sqrt{\pi}}{2}"}

    return None
