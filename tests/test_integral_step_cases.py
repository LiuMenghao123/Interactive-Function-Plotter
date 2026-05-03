import sympy as sp

from backend.calc_integral_cases_basic import build_basic_integral_case
from backend.calc_integral_cases_college import build_college_integral_case
from backend.calc_integral_steps import append_integral_steps


def test_basic_integral_case_matches_arctan_pattern():
    x = sp.symbols("x")
    case = build_basic_integral_case(1 / (1 + x**2), x)

    assert case is not None
    assert sp.simplify(case["antiderivative"] - sp.atan(x)) == 0
    assert any(
        step["title"] == "Recognize the Arctangent Pattern" for step in case["steps"]
    )


def test_basic_integral_case_matches_polynomial_sum():
    x = sp.symbols("x")
    case = build_basic_integral_case(x**2 + 2 * x + 1, x)

    assert case is not None
    expected = x**3 / 3 + x**2 + x
    assert sp.simplify(case["antiderivative"] - expected) == 0
    assert any(step["title"] == "Recognize a Polynomial" for step in case["steps"])


def test_college_integral_case_matches_integration_by_parts_pattern():
    x = sp.symbols("x")
    case = build_college_integral_case(x * sp.exp(x), x)

    assert case is not None
    expected = sp.exp(x) * (x - 1)
    assert sp.simplify(case["antiderivative"] - expected) == 0
    assert any(step["title"] == "Choose Integration by Parts" for step in case["steps"])


def test_append_integral_steps_supports_short_definite_integral_syntax():
    steps = []
    append_integral_steps(steps, "int x 0 1", r"\frac{1}{2}")

    titles = [step["title"] for step in steps]
    assert "Recognize a Definite Integral" in titles
    assert "Apply the Fundamental Theorem of Calculus" in titles
