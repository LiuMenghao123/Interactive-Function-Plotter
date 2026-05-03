import pytest

from backend.numeric_core import _find_roots_bisection


def test_bisection_finds_root_in_bracket():
    fn = lambda x: x**2 - 4
    root = _find_roots_bisection(fn, 0.0, 3.0, fn(0.0), fn(3.0))
    assert root == pytest.approx(2.0, rel=1e-8, abs=1e-8)


def test_bisection_returns_none_without_sign_change():
    fn = lambda x: x**2 + 1
    root = _find_roots_bisection(fn, -1.0, 1.0, fn(-1.0), fn(1.0))
    assert root is None


def test_bisection_returns_endpoint_when_endpoint_is_root():
    fn = lambda x: x - 5
    root = _find_roots_bisection(fn, 5.0, 9.0, fn(5.0), fn(9.0))
    assert root == 5.0
