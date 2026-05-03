import pytest
from sympy import I

from backend.math_parser import discover_params, safe_parse


def test_safe_parse_empty_expression_raises_value_error():
    with pytest.raises(ValueError):
        safe_parse("")


def test_safe_parse_invalid_symbol_raises_exception():
    with pytest.raises(Exception):
        safe_parse("@@@")


def test_safe_parse_complex_input_returns_imaginary_unit():
    parsed = safe_parse("sqrt(-1)")
    assert parsed == I


def test_safe_parse_accepts_custom_parameter_symbol():
    parsed = safe_parse("a*x + 1", extra_symbols={"a"})
    assert str(parsed) == "a*x + 1"


def test_discover_params_returns_only_non_axis_symbols():
    params = discover_params(["a*x + b", "sin(x) + c", "y + d"])
    assert params == ["a", "b", "c", "d"]
