
"""Focused tests for the exact load metric convention."""

import numpy as np
import pytest
from scipy.integrate import quad

from src.evaluation import load_integrals


@pytest.mark.parametrize("control, expected", [
    ("left", (20, 200)),
    ("right", (60, 1350)),
    ("linear", (40, 2050 / 3)),
])
def test_nonuniform_grid(control, expected):
    result = load_integrals(
        [0, 1, 3],
        [0, 10, 25],
        control,
    )

    assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    "control", ["left", "right", "linear"]
)
def test_constant_and_zero_control(control):
    assert load_integrals(
        [0, 1, 4], [50, 50, 50], control
    ) == (200, 10000)

    assert load_integrals(
        [0, 1, 4], [0, 0, 0], control
    ) == (0, 0)


def test_unused_endpoints():
    assert load_integrals(
        [0, 1, 2], [10, 20, 99], "left"
    ) == (30, 500)

    assert load_integrals(
        [0, 1, 2], [99, 10, 20], "right"
    ) == (30, 500)


def test_linear_against_independent_quadrature():
    t = np.array([0.0, 0.25, 2.0, 5.0])
    w = np.array([25.0, 90.0, 12.0, 80.0])

    expected = tuple(
        quad(
            lambda s: np.interp(s, t, w)**power,
            t[0],
            t[-1],
            points=t[1:-1],
        )[0]
        for power in (1, 2)
    )

    assert load_integrals(
        t, w, "linear"
    ) == pytest.approx(expected)


def test_nonmutation():
    t = np.array([0.0, 1.0])
    w = np.array([20.0, 70.0])

    load_integrals(t, w, "linear")

    np.testing.assert_array_equal(t, [0, 1])
    np.testing.assert_array_equal(w, [20, 70])


@pytest.mark.parametrize("t, w, control", [
    ([0], [10], "left"),
    ([0, 1], [10], "left"),
    ([0, 0], [10, 20], "left"),
    ([1, 0], [10, 20], "left"),
    ([0, np.inf], [10, 20], "left"),
    ([0, 1], [np.nan, 20], "left"),
    ([0, 1], [-1, 20], "left"),
    ([0, 1], [10, 101], "left"),
    ([0, 1], [10, 20], "unknown"),
    ([0, 1], [1j, 20], "left"),
    ([0, 1], [True, False], "left"),
    ([[0, 1]], [10, 20], "left"),
    ([0, 1], ["10", "20"], "left"),
    ([-1e308, 1e308], [10, 20], "left"),
    ([0, 1e308], [100, 100], "left"),
])
def test_invalid_input(t, w, control):
    with pytest.raises(ValueError):
        load_integrals(t, w, control)
