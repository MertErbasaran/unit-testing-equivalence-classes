"""Tests für classify_temperature: Äquivalenzklassen und Grenzwerte."""

import math

import pytest

from testing_examples.discrete import classify_temperature

# Schritt 1: Äquivalenzklassen, ein Repräsentant pro Klasse


@pytest.mark.parametrize(
    ("temp", "expected"),
    [
        (-5.0, "freezing"),
        (5.0, "cold"),
        (15.0, "mild"),
        (25.0, "warm"),
        (35.0, "hot"),
    ],
)
def test_classify_temperature_valid_class(temp: float, expected: str) -> None:
    assert classify_temperature(temp) == expected


def test_classify_temperature_nan_raises() -> None:
    with pytest.raises(ValueError):
        classify_temperature(math.nan)


# Schritt 2: Grenzwerte, je knapp darunter / genau darauf / knapp darüber


@pytest.mark.parametrize(
    ("temp", "expected"),
    [
        # Grenze 0
        (-0.01, "freezing"),
        (0.0, "cold"),
        (0.01, "cold"),
        # Grenze 10
        (9.99, "cold"),
        (10.0, "mild"),
        (10.01, "mild"),
        # Grenze 20
        (19.99, "mild"),
        (20.0, "warm"),
        (20.01, "warm"),
        # Grenze 30
        (29.99, "warm"),
        (30.0, "hot"),
        (30.01, "hot"),
    ],
)
def test_classify_temperature_boundary(temp: float, expected: str) -> None:
    assert classify_temperature(temp) == expected


# Schritt 4: Sonderwerte


def test_classify_temperature_negative_zero_is_cold() -> None:
    assert classify_temperature(-0.0) == "cold"


@pytest.mark.parametrize(
    ("temp", "expected"),
    [
        (math.inf, "hot"),
        (-math.inf, "freezing"),
    ],
)
def test_classify_temperature_infinity(temp: float, expected: str) -> None:
    assert classify_temperature(temp) == expected
