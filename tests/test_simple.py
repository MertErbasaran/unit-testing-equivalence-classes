"""Tests für absolute_value(x) und sign(x).

absolute_value
    Klassen     positiv (5.0 -> 5.0), negativ (-3.0 -> 3.0), null (0.0 -> 0.0)
    Grenzen     um null: -1e-6, 0.0, -0.0 (bleibt -0.0), 1e-6
                Extremwerte: sys.float_info.max, sys.float_info.min, 5e-324, jeweils mit Minus
                nan (ergibt nan)

sign
    Klassen     positiv (5.0 -> 1), negativ (-3.0 -> -1), null (0.0 -> 0), nan (ValueError)
    Grenzen     um null: -1e-6, 0.0, -0.0 (ergibt 0), 1e-6
                Extremwerte: sys.float_info.max, sys.float_info.min, 5e-324, jeweils mit Minus

Offene Fragen
    inf und -inf: Die Docstrings sagen nichts dazu, darum nicht getestet.
"""

import math
import sys

import pytest

from testing_examples.simple import absolute_value, sign

FMAX = sys.float_info.max  # größter endlicher Float
FMIN = sys.float_info.min  # kleinster positiver normalisierter Float
TINY = 5e-324  # kleinster positiver Float


# absolute_value


@pytest.mark.parametrize(("x", "expected"), [(5.0, 5.0), (-3.0, 3.0), (0.0, 0.0)])
def test_absolute_value_classes(x: float, expected: float):
    assert absolute_value(x) == expected


@pytest.mark.parametrize(("x", "expected"), [(-1e-6, 1e-6), (0.0, 0.0), (1e-6, 1e-6)])
def test_absolute_value_boundary_zero(x: float, expected: float):
    assert absolute_value(x) == expected


def test_absolute_value_negative_zero():
    result = absolute_value(-0.0)
    assert result == 0.0
    assert math.copysign(1.0, result) == -1.0  # Vorzeichen bleibt negativ


@pytest.mark.parametrize(
    ("x", "expected"),
    [(FMAX, FMAX), (-FMAX, FMAX), (FMIN, FMIN), (-FMIN, FMIN), (TINY, TINY), (-TINY, TINY)],
)
def test_absolute_value_extreme_values(x: float, expected: float):
    assert absolute_value(x) == expected


def test_absolute_value_nan():
    assert math.isnan(absolute_value(math.nan))


# sign


@pytest.mark.parametrize(("x", "expected"), [(5.0, 1), (-3.0, -1), (0.0, 0)])
def test_sign_classes(x: float, expected: int):
    assert sign(x) == expected


def test_sign_nan_raises():
    with pytest.raises(ValueError):
        sign(math.nan)


@pytest.mark.parametrize(("x", "expected"), [(-1e-6, -1), (0.0, 0), (-0.0, 0), (1e-6, 1)])
def test_sign_boundary_zero(x: float, expected: int):
    assert sign(x) == expected


@pytest.mark.parametrize(
    ("x", "expected"),
    [(FMAX, 1), (-FMAX, -1), (FMIN, 1), (-FMIN, -1), (TINY, 1), (-TINY, -1)],
)
def test_sign_extreme_values(x: float, expected: int):
    assert sign(x) == expected
