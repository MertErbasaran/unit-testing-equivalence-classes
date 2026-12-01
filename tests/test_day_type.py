"""Tests für day_type: Äquivalenzklassen und Grenzwerte.

Offene Fragen (im Docstring von day_type nicht festgelegt, daher nicht getestet):
    - Was soll bei None passieren? Der Typ ist str, ein Fehler ist nicht dokumentiert.
    - Gilt "Groß- und Kleinschreibung spielen keine Rolle" auch für Nicht-ASCII-Buchstaben,
      z. B. "FRİDAY" mit türkischem İ? .lower() ergibt dann nicht "friday".
"""

import pytest

from testing_examples.discrete import day_type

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
