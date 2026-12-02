"""Tests für reciprocal_sum, calculate_ray_slope und triangle_type aus intermediate.py.

reciprocal_sum
    Äquivalenzklassen
        Summe positiv    x + y + z >= 1e-10          Repräsentant (1.0, 2.0, 1.0)     erwartet 0.25
        Summe negativ    x + y + z <= -1e-10         Repräsentant (-1.0, -2.0, -1.0)  erwartet -0.25
        Summe nahe null  |x + y + z| < 1e-10         Repräsentant (1.0, -2.0, 1.0)    erwartet ZeroDivisionError

    Grenzen
        +1e-10           9.9e-11 (ZeroDivisionError), 1e-10 (1e10), 1.01e-10 (etwa 9.90099e9)
        -1e-10           -9.9e-11 (ZeroDivisionError), -1e-10 (-1e10), -1.01e-10 (etwa -9.90099e9)
        0                0.0 und -0.0 (ZeroDivisionError)
        berechnete Summe (1e20, 1.0, -1e20): 1e20 + 1.0 ist 1e20, die berechnete Summe also 0.0 (ZeroDivisionError)
                         (1e20, -1e20, 1.0): berechnete Summe 1.0 (erwartet 1.0)
        Extremwerte      (sys.float_info.max, 0.0, 0.0): etwa 5.56e-309, subnormal, aber größer als 0

calculate_ray_slope
    Äquivalenzklassen
        fallend          0 < Winkel < 90             Repräsentant 45.0     erwartet etwa -1.0
        steigend         -90 < Winkel < 0            Repräsentant -45.0    erwartet etwa 1.0
        waagerecht       Winkel == 0                 Repräsentant 0.0      erwartet 0.0
        senkrecht        Winkel == -90 oder 90       Repräsentant 90.0     erwartet None
        außerhalb        Winkel < -90 oder > 90      Repräsentant 100.0    erwartet ValueError
        nan                                          Repräsentant nan      erwartet ValueError

    Grenzen
        90               89.99 (etwa -5729.58), 90.0 (None), 90.01 (ValueError)
        -90              -90.01 (ValueError), -90.0 (None), -89.99 (etwa 5729.58)
        0                -0.01 (etwa 1.745e-4), 0.0 und -0.0 (0.0), 0.01 (etwa -1.745e-4)
        nicht endlich    inf und -inf (ValueError)

triangle_type
    Äquivalenzklassen
        equilateral      a == b == c                 Repräsentant (3.0, 3.0, 3.0)    erwartet "equilateral"
        isosceles        genau zwei gleich           Repräsentant (3.0, 3.0, 5.0)    erwartet "isosceles"
        scalene          alle verschieden            Repräsentant (3.0, 4.0, 5.0)    erwartet "scalene"
        invalid          eine Summe zweier Seiten <= dritte Seite
                                                     Repräsentant (1.0, 2.0, 10.0)   erwartet "invalid"
        Seite ungültig   null, negativ, inf, nan     Repräsentant (0.0, 3.0, 3.0)    erwartet ValueError

    Grenzen
        Dreiecksungleichung  Summe zweier Seiten knapp größer (gültig), genau gleich (invalid, „größer als“
                             ist streng), knapp kleiner (invalid) als die dritte Seite, für jede der drei Positionen
        isosceles            welches Seitenpaar gleich ist: a == b, b == c, a == c
        Seitenlänge          -0.0 und 0.0 (ValueError), 5e-324 (gültig), -1.0 (ValueError)
        Extremwerte          sys.float_info.max (gültig, a + b läuft zu inf über und bleibt größer als c)
                             inf und nan (ValueError)

Gefundener Fehler
    triangle_type lieferte für (1.0, 2.0, 3.0) "scalene" statt "invalid": Der Code prüfte a + b < c
    statt a + b <= c, ein entartetes Dreieck (Summe genau gleich der dritten Seite) galt als gültig.

Offene Fragen
    reciprocal_sum: Was gilt für nan und inf als Summand oder für eine Summe, die zu inf überläuft?
    Der Docstring legt das nicht fest, darum ist es nicht getestet.
"""

import math
import sys

import pytest

from testing_examples.intermediate import calculate_ray_slope, reciprocal_sum, triangle_type

INF = math.inf
FMAX = sys.float_info.max  # größter endlicher Float, etwa 1.8e308
FMIN_NORM_POS = sys.float_info.min  # kleinster positiver normalisierter Float, etwa 2.2e-308
FMIN_SUB_POS = 5e-324  # kleinster positiver Float (subnormal)


# reciprocal_sum: Äquivalenzklassen


def test_reciprocal_sum_positive():
    """Klasse Summe positiv (Repräsentant 1.0 + 2.0 + 1.0 = 4.0)"""
    assert reciprocal_sum(1.0, 2.0, 1.0) == pytest.approx(0.25)


def test_reciprocal_sum_negative():
    """Klasse Summe negativ (Repräsentant -1.0 - 2.0 - 1.0 = -4.0)"""
    assert reciprocal_sum(-1.0, -2.0, -1.0) == pytest.approx(-0.25)


def test_reciprocal_sum_near_zero_raises():
    """Klasse Summe nahe null (Repräsentant 1.0 - 2.0 + 1.0 = 0.0)"""
    with pytest.raises(ZeroDivisionError):
        reciprocal_sum(1.0, -2.0, 1.0)


# reciprocal_sum: Grenzen bei +1e-10 und -1e-10


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        pytest.param(1e-10, 1e10, id="genau darauf positiv"),
        pytest.param(1.01e-10, 9900990099.009901, id="knapp darueber positiv"),
        pytest.param(-1e-10, -1e10, id="genau darauf negativ"),
        pytest.param(-1.01e-10, -9900990099.009901, id="knapp darueber negativ"),
    ],
)
def test_reciprocal_sum_boundary_threshold(x: float, expected: float):
    """Ein Betrag von genau 1e-10 ist nicht kleiner als 1e-10, das Ergebnis wird berechnet"""
    assert reciprocal_sum(x, 0.0, 0.0) == pytest.approx(expected, rel=1e-9)


@pytest.mark.parametrize(
    "x",
    [
        pytest.param(9.9e-11, id="knapp darunter positiv"),
        pytest.param(-9.9e-11, id="knapp darunter negativ"),
        pytest.param(0.0, id="null"),
        pytest.param(-0.0, id="negative Null"),
    ],
)
def test_reciprocal_sum_boundary_threshold_raises(x: float):
    """Betrag unter 1e-10: ZeroDivisionError"""
    with pytest.raises(ZeroDivisionError, match="too close to zero"):
        reciprocal_sum(x, 0.0, 0.0)


# reciprocal_sum: Grenzen der berechneten Summe


def test_reciprocal_sum_boundary_computed_sum_cancels_raises():
    """1e20 + 1.0 ist als Float 1e20, die berechnete Summe ist also 0.0, nicht 1.0"""
    with pytest.raises(ZeroDivisionError):
        reciprocal_sum(1e20, 1.0, -1e20)


def test_reciprocal_sum_boundary_computed_sum_other_order():
    """In anderer Reihenfolge ist die berechnete Summe 1.0"""
    assert reciprocal_sum(1e20, -1e20, 1.0) == 1.0


def test_reciprocal_sum_boundary_max_finite_float():
    """1 / FMAX ist subnormal, aber nicht 0"""
    result = reciprocal_sum(FMAX, 0.0, 0.0)
    assert result > 0
    assert result < FMIN_NORM_POS


# calculate_ray_slope: Äquivalenzklassen


def test_calculate_ray_slope_falling():
    """Klasse fallend (Repräsentant 45.0): Steigung etwa -1.0"""
    assert calculate_ray_slope(45.0) == pytest.approx(-1.0)


def test_calculate_ray_slope_rising():
    """Klasse steigend (Repräsentant -45.0): Steigung etwa 1.0"""
    assert calculate_ray_slope(-45.0) == pytest.approx(1.0)


def test_calculate_ray_slope_horizontal():
    """Klasse waagerecht (Repräsentant 0.0): Steigung exakt 0.0"""
    assert calculate_ray_slope(0.0) == 0.0


def test_calculate_ray_slope_vertical():
    """Klasse senkrecht (Repräsentant 90.0): None"""
    assert calculate_ray_slope(90.0) is None


@pytest.mark.parametrize("angle", [100.0, math.nan])
def test_calculate_ray_slope_invalid_raises(angle: float):
    """Klassen außerhalb und nan: ValueError"""
    with pytest.raises(ValueError):
        calculate_ray_slope(angle)


# calculate_ray_slope: Grenzen bei 90 und -90


@pytest.mark.parametrize(
    ("angle", "expected"),
    [
        pytest.param(89.99, -5729.577893128937, id="knapp unter 90"),
        pytest.param(-89.99, 5729.577893128937, id="knapp ueber minus 90"),
    ],
)
def test_calculate_ray_slope_boundary_near_vertical(angle: float, expected: float):
    """Kurz vor der Senkrechten wird die Steigung sehr groß, bleibt aber endlich"""
    assert calculate_ray_slope(angle) == pytest.approx(expected, rel=1e-9)


@pytest.mark.parametrize("angle", [90.0, -90.0])
def test_calculate_ray_slope_boundary_exactly_vertical(angle: float):
    """Genau -90 und 90: None"""
    assert calculate_ray_slope(angle) is None


@pytest.mark.parametrize(
    "angle",
    [
        pytest.param(90.01, id="knapp ueber 90"),
        pytest.param(-90.01, id="knapp unter minus 90"),
        pytest.param(INF, id="inf"),
        pytest.param(-INF, id="minus inf"),
    ],
)
def test_calculate_ray_slope_boundary_outside_raises(angle: float):
    """Außerhalb von -90 bis 90: ValueError"""
    with pytest.raises(ValueError, match="between -90 and 90"):
        calculate_ray_slope(angle)


# calculate_ray_slope: Grenze bei 0


@pytest.mark.parametrize(
    ("angle", "expected"),
    [
        pytest.param(-0.01, 0.0001745329269716253, id="knapp darunter"),
        pytest.param(0.01, -0.0001745329269716253, id="knapp darueber"),
    ],
)
def test_calculate_ray_slope_boundary_near_zero(angle: float, expected: float):
    """Um null wechselt die Steigung das Vorzeichen: negative Winkel steigen, positive fallen"""
    assert calculate_ray_slope(angle) == pytest.approx(expected, rel=1e-9, abs=0)


@pytest.mark.parametrize("angle", [0.0, -0.0])
def test_calculate_ray_slope_boundary_exactly_zero(angle: float):
    """Genau null, auch die negative Null: Steigung 0.0"""
    assert calculate_ray_slope(angle) == 0.0


# triangle_type: Äquivalenzklassen


@pytest.mark.parametrize(
    ("a", "b", "c", "expected"),
    [
        pytest.param(3.0, 3.0, 3.0, "equilateral", id="equilateral"),
        pytest.param(3.0, 3.0, 5.0, "isosceles", id="isosceles"),
        pytest.param(3.0, 4.0, 5.0, "scalene", id="scalene"),
        pytest.param(1.0, 2.0, 10.0, "invalid", id="invalid"),
    ],
)
def test_triangle_type_classes(a: float, b: float, c: float, expected: str):
    """Ein Repräsentant pro Dreiecksart"""
    assert triangle_type(a, b, c) == expected


def test_triangle_type_zero_side_raises():
    """Klasse Seite ungültig (Repräsentant 0.0)"""
    with pytest.raises(ValueError):
        triangle_type(0.0, 3.0, 3.0)


# triangle_type: Grenzen der Dreiecksungleichung, für jede Position der längsten Seite


@pytest.mark.parametrize(
    ("a", "b", "c"),
    [
        pytest.param(1.0, 2.0, 2.99, id="c knapp kleiner als a plus b"),
        pytest.param(1.0, 2.99, 2.0, id="b knapp kleiner als a plus c"),
        pytest.param(2.99, 1.0, 2.0, id="a knapp kleiner als b plus c"),
    ],
)
def test_triangle_type_boundary_inequality_just_valid(a: float, b: float, c: float):
    """Summe zweier Seiten knapp größer als die dritte: gültiges Dreieck"""
    assert triangle_type(a, b, c) == "scalene"


@pytest.mark.parametrize(
    ("a", "b", "c"),
    [
        pytest.param(1.0, 2.0, 3.0, id="a plus b gleich c"),
        pytest.param(1.0, 3.0, 2.0, id="a plus c gleich b"),
        pytest.param(3.0, 1.0, 2.0, id="b plus c gleich a"),
        pytest.param(1.0, 1.0, 2.0, id="isosceles entartet"),
    ],
)
def test_triangle_type_boundary_inequality_exactly_equal(a: float, b: float, c: float):
    """Summe genau gleich der dritten Seite: Laut Docstring muss sie größer sein, also invalid"""
    assert triangle_type(a, b, c) == "invalid"


@pytest.mark.parametrize(
    ("a", "b", "c"),
    [
        pytest.param(1.0, 2.0, 3.01, id="c knapp groesser als a plus b"),
        pytest.param(1.0, 3.01, 2.0, id="b knapp groesser als a plus c"),
        pytest.param(3.01, 1.0, 2.0, id="a knapp groesser als b plus c"),
    ],
)
def test_triangle_type_boundary_inequality_just_invalid(a: float, b: float, c: float):
    """Summe zweier Seiten knapp kleiner als die dritte: invalid"""
    assert triangle_type(a, b, c) == "invalid"


# triangle_type: Grenzen bei isosceles, welches Paar gleich ist


@pytest.mark.parametrize(
    ("a", "b", "c"),
    [
        pytest.param(3.0, 3.0, 5.0, id="a gleich b"),
        pytest.param(5.0, 3.0, 3.0, id="b gleich c"),
        pytest.param(3.0, 5.0, 3.0, id="a gleich c"),
        pytest.param(3.0, 3.0, 3.01, id="knapp nicht equilateral"),
    ],
)
def test_triangle_type_boundary_isosceles_pairs(a: float, b: float, c: float):
    """Genau zwei Seiten gleich, egal an welcher Position"""
    assert triangle_type(a, b, c) == "isosceles"


# triangle_type: Grenzen der Seitenlänge


@pytest.mark.parametrize(
    "side",
    [
        pytest.param(-1.0, id="negativ"),
        pytest.param(-0.0, id="negative Null"),
        pytest.param(0.0, id="null"),
        pytest.param(INF, id="inf"),
        pytest.param(math.nan, id="nan"),
    ],
)
def test_triangle_type_boundary_invalid_side_raises(side: float):
    """Null, negativ oder nicht endlich: ValueError, hier jeweils an der letzten Position"""
    with pytest.raises(ValueError, match="positive and finite"):
        triangle_type(3.0, 3.0, side)


@pytest.mark.parametrize(
    "side",
    [
        pytest.param(FMIN_SUB_POS, id="kleinster positiver Float"),
        pytest.param(FMAX, id="FMAX"),
    ],
)
def test_triangle_type_boundary_extreme_valid_side(side: float):
    """Kleinster und größter endlicher Float sind gültige Seiten"""
    assert triangle_type(side, side, side) == "equilateral"
