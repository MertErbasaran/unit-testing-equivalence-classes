"""Tests für discrete.py: calculate_grade, classify_temperature und day_type.

Äquivalenzklassen, Grenzwerte und Sonderwerte.

Offene Fragen (im Docstring von day_type nicht festgelegt, daher nicht getestet):
    - Was soll bei None passieren? Der Typ ist str, ein Fehler ist nicht dokumentiert.
    - Gilt "Groß- und Kleinschreibung spielen keine Rolle" auch für Nicht-ASCII-Buchstaben,
      z. B. "FRİDAY" mit türkischem İ? .lower() ergibt dann nicht "friday".
"""

import math

import pytest

from testing_examples.discrete import calculate_grade, classify_temperature, day_type

# =====================================================================
# calculate_grade
# =====================================================================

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


# Schritt 2 und 3: Grenzwerte, je knapp darunter / genau darauf / knapp darüber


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


# =====================================================================
# classify_temperature
# =====================================================================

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


# Schritt 2 und 3: Grenzwerte, je knapp darunter / genau darauf / knapp darüber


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


# =====================================================================
# day_type
# =====================================================================

# Schritt 1: Äquivalenzklassen, ein Repräsentant pro Klasse


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        ("wednesday", "weekday"),
        ("sunday", "weekend"),
        ("Montag", "invalid"),
    ],
)
def test_day_type_class(day: str, expected: str) -> None:
    assert day_type(day) == expected


# Schritt 2 und 3: Grenzen, je knapp daneben / genau darauf / knapp daneben


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        ("monda", "invalid"),
        ("monday", "weekday"),
        ("mondayy", "invalid"),
    ],
)
def test_day_type_boundary_word_length(day: str, expected: str) -> None:
    assert day_type(day) == expected


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        ("friday", "weekday"),
        ("saturday", "weekend"),
        ("sunday", "weekend"),
    ],
)
def test_day_type_boundary_weekday_to_weekend(day: str, expected: str) -> None:
    assert day_type(day) == expected


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        ("monday", "weekday"),
        ("Monday", "weekday"),
        ("MONDAY", "weekday"),
        ("SaTuRdAy", "weekend"),
    ],
)
def test_day_type_boundary_case_insensitive(day: str, expected: str) -> None:
    assert day_type(day) == expected


@pytest.mark.parametrize("day", [" monday", "monday ", " monday "])
def test_day_type_boundary_whitespace_is_invalid(day: str) -> None:
    assert day_type(day) == "invalid"


def test_day_type_empty_string_is_invalid() -> None:
    assert day_type("") == "invalid"


# Schritt 4: Sonderwerte


@pytest.mark.parametrize("day", ["mon", "sat"])
def test_day_type_abbreviation_is_invalid(day: str) -> None:
    assert day_type(day) == "invalid"


@pytest.mark.parametrize("day", ["monday\t", "monday\n"])
def test_day_type_other_whitespace_is_invalid(day: str) -> None:
    assert day_type(day) == "invalid"
