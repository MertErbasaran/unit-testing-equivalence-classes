"""Tests für calculate_grade: Äquivalenzklassen und Grenzwerte."""

import math

import pytest

from testing_examples.discrete import calculate_grade

# Schritt 1: Äquivalenzklassen, ein Repräsentant pro Klasse


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (30.0, "F"),
        (65.0, "D"),
        (75.0, "C"),
        (85.0, "B"),
        (95.0, "A"),
    ],
)
def test_calculate_grade_valid_class(score: float, expected: str) -> None:
    assert calculate_grade(score) == expected


@pytest.mark.parametrize("score", [-10.0, 150.0, math.nan])
def test_calculate_grade_invalid_class_raises(score: float) -> None:
    with pytest.raises(ValueError):
        calculate_grade(score)


# Schritt 2: Grenzwerte, je knapp darunter / genau darauf / knapp darüber


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        # Grenze 0
        (0.0, "F"),
        (0.01, "F"),
        # Grenze 60
        (59.99, "F"),
        (60.0, "D"),
        (60.01, "D"),
        # Grenze 70
        (69.99, "D"),
        (70.0, "C"),
        (70.01, "C"),
        # Grenze 80
        (79.99, "C"),
        (80.0, "B"),
        (80.01, "B"),
        # Grenze 90
        (89.99, "B"),
        (90.0, "A"),
        (90.01, "A"),
        # Grenze 100
        (99.99, "A"),
        (100.0, "A"),
    ],
)
def test_calculate_grade_boundary(score: float, expected: str) -> None:
    assert calculate_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, 100.01])
def test_calculate_grade_boundary_outside_range_raises(score: float) -> None:
    with pytest.raises(ValueError):
        calculate_grade(score)


# Schritt 4: Sonderwerte


def test_calculate_grade_negative_zero_is_f() -> None:
    assert calculate_grade(-0.0) == "F"


@pytest.mark.parametrize("score", [math.inf, -math.inf])
def test_calculate_grade_infinity_raises(score: float) -> None:
    with pytest.raises(ValueError):
        calculate_grade(score)
