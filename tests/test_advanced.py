"""Tests fuer find_max und moving_average.

Aequivalenzklassen

find_max:
    - Leere Liste -> None
    - Eine Zahl -> diese Zahl
    - Zwei oder mehrere Zahlen -> groesster Wert
    - Negative Zahlen -> groesste (am wenigsten negative) Zahl
    - Mehrere gleiche Maximalwerte -> dieser Maximalwert

moving_average:
    - window < 1 -> ValueError
    - window == 1 -> einzelne Werte bleiben unveraendert
    - 1 < window < len(values) -> mehrere Mittelwerte
    - window == len(values) -> genau ein Mittelwert
    - window > len(values) -> ValueError

Grenzen

find_max:
    - Listenlaenge 0, 1 und 2
    - Maximum am Anfang, in der Mitte und am Ende

moving_average:
    - Untere Grenze: window 0, 1 und 2
    - Obere Grenze bei vier Werten: window 3, 4 und 5
    - Listen mit 0, 1 und 2 Elementen

Offene Fragen

find_max:
    - nan ist laut Docstring nicht erlaubt und wird deshalb nicht getestet.

moving_average:
    - Der Docstring legt das Verhalten von -0.0, subnormalen Zahlen,
      Extremwerten, inf und nan nicht ausdruecklich fest.
"""

import math
import sys

import pytest

from testing_examples.advanced import find_max, moving_average

# --------------------------------------------------
# TESTS FUER find_max
# --------------------------------------------------


def test_find_max_empty_list_returns_none():
    """Eine leere Liste soll None zurueckgeben."""
    assert find_max([]) is None


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        pytest.param([42.0], 42.0, id="one-element"),
        pytest.param([2.0, 5.0], 5.0, id="two-elements"),
        pytest.param([9.0, 2.0, 1.0], 9.0, id="maximum-first"),
        pytest.param([1.0, 9.0, 2.0], 9.0, id="maximum-middle"),
        pytest.param([1.0, 2.0, 9.0], 9.0, id="maximum-last"),
        pytest.param([-5.0, -2.0, -8.0], -2.0, id="all-negative"),
        pytest.param([1.0, 9.0, 9.0, 2.0], 9.0, id="maximum-twice"),
    ],
)
def test_find_max_returns_largest_value(values: list[float], expected: float):
    """Der groesste Wert soll unabhaengig von seiner Position gefunden werden."""
    assert find_max(values) == expected


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        pytest.param([-1.0, -0.0], -0.0, id="negative-zero"),
        pytest.param([0.0, 5e-324], 5e-324, id="smallest-positive-subnormal"),
        pytest.param(
            [0.0, sys.float_info.min],
            sys.float_info.min,
            id="smallest-positive-normal",
        ),
        pytest.param(
            [0.0, sys.float_info.max],
            sys.float_info.max,
            id="largest-finite-float",
        ),
        pytest.param(
            [sys.float_info.max, math.inf],
            math.inf,
            id="positive-infinity",
        ),
    ],
)
def test_find_max_float_special_values(values: list[float], expected: float):
    """Kleine, grosse und unendliche Floats muessen richtig verglichen werden."""
    assert find_max(values) == expected


# --------------------------------------------------
# TESTS FUER moving_average
# --------------------------------------------------


@pytest.mark.parametrize(
    ("values", "window", "expected"),
    [
        pytest.param(
            [2.0, 4.0, 6.0, 8.0],
            1,
            [2.0, 4.0, 6.0, 8.0],
            id="window-one",
        ),
        pytest.param(
            [2.0, 4.0, 6.0, 8.0],
            2,
            [3.0, 5.0, 7.0],
            id="window-two",
        ),
        pytest.param(
            [2.0, 4.0, 6.0, 8.0],
            3,
            [4.0, 6.0],
            id="window-three",
        ),
        pytest.param(
            [2.0, 4.0, 6.0, 8.0],
            4,
            [5.0],
            id="window-equals-list-length",
        ),
        pytest.param(
            [7.0],
            1,
            [7.0],
            id="one-element-list",
        ),
        pytest.param(
            [2.0, 4.0],
            2,
            [3.0],
            id="two-element-list-full-window",
        ),
        pytest.param(
            [-4.0, -2.0, 0.0, 2.0],
            2,
            [-3.0, -1.0, 1.0],
            id="negative-and-zero-values",
        ),
        pytest.param(
            [0.5, 1.5, 2.5],
            2,
            [1.0, 2.0],
            id="decimal-values",
        ),
    ],
)
def test_moving_average_valid_windows(
    values: list[float],
    window: int,
    expected: list[float],
):
    """Gueltige Fenster muessen die korrekten Mittelwerte liefern."""
    result = moving_average(values, window)
    assert result == pytest.approx(expected, rel=1e-9, abs=0)


def test_moving_average_window_zero_raises_value_error():
    """window=0 liegt unter der erlaubten Mindestgroesse 1."""
    with pytest.raises(ValueError):
        moving_average([2.0, 4.0, 6.0, 8.0], 0)


def test_moving_average_window_larger_than_list_raises_value_error():
    """window=5 ist groesser als die Listenlaenge 4."""
    with pytest.raises(ValueError):
        moving_average([2.0, 4.0, 6.0, 8.0], 5)


def test_moving_average_empty_list_raises_value_error():
    """Bei einer leeren Liste ist window=1 ungueltig."""
    with pytest.raises(ValueError):
        moving_average([], 1)
