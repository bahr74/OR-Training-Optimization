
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

from src.evaluation import summarize
from src.model import athlete_parameters, simulate


OBJECTIVE = {
    "A": 0.0003,
    "definition": (
        "terminal_fitness_minus_fatigue_minus_squared_load_integral"
    ),
}

BOUNDS = {
    "lower": 0.0,
    "upper": 100.0,
}

SETTINGS = {
    "method": "exact",
    "control": "left",
    "time_unit": "day",
    "load_unit": "percent",
    "state_unit": "arbitrary",
}

INITIAL_STATE = {
    "fitness": 0.0,
    "fatigue": 0.0,
    "performance_offset": 0.0,
}


def make_trajectory(load, time=None, control="left"):
    """Generate a test trajectory using the shared simulator."""

    if time is None:
        time = np.arange(len(load), dtype=float)

    settings = {
        **SETTINGS,
        "control": control,
    }

    return simulate(
        time,
        load,
        athlete_parameters("athlete_1"),
        INITIAL_STATE,
        settings,
    )


def test_summary_terminal_states():
    trajectory = make_trajectory([20, 50, 80, 80])

    metrics = summarize(
        trajectory, OBJECTIVE, BOUNDS, SETTINGS
    )

    assert metrics["final_performance"] == pytest.approx(
        trajectory["performance"][-1]
    )

    assert metrics["final_fitness"] == pytest.approx(
        trajectory["fitness"][-1]
    )

    assert metrics["final_fatigue"] == pytest.approx(
        trajectory["fatigue"][-1]
    )

    assert metrics["max_fatigue"] == pytest.approx(
        np.max(trajectory["fatigue"])
    )


def test_summary_constant_load():
    trajectory = make_trajectory(
        np.full(129, 50.0)
    )

    metrics = summarize(
        trajectory, OBJECTIVE, BOUNDS, SETTINGS
    )

    assert metrics["cumulative_load"] == 6400.0
    assert metrics["squared_load_integral"] == 320000.0
    assert metrics["max_daily_load_change"] == 0.0
    assert metrics["max_bound_violation"] == 0.0

    assert metrics["final_performance"] == pytest.approx(
        242.532732, abs=1e-6
    )


def test_summary_efficiency():
    trajectory = make_trajectory([50, 50, 50])

    metrics = summarize(
        trajectory, OBJECTIVE, BOUNDS, SETTINGS
    )

    expected = trajectory["performance"][-1] / 100

    assert metrics["training_efficiency"] == pytest.approx(
        expected
    )

    assert metrics["efficiency_status"] == "defined"


def test_summary_zero_load():
    trajectory = make_trajectory([0, 0, 0])

    metrics = summarize(
        trajectory, OBJECTIVE, BOUNDS, SETTINGS
    )

    assert metrics["cumulative_load"] == 0.0
    assert metrics["final_performance"] == 0.0
    assert metrics["max_fatigue"] == 0.0
    assert metrics["objective_value"] == 0.0
    assert metrics["training_efficiency"] is None

    assert (
        metrics["efficiency_status"]
        == "undefined_zero_load"
    )


def test_summary_objective():
    trajectory = make_trajectory([20, 40, 40])

    metrics = summarize(
        trajectory, OBJECTIVE, BOUNDS, SETTINGS
    )

    expected = (
        trajectory["fitness"][-1]
        - trajectory["fatigue"][-1]
        - 0.0003 * (20**2 + 40**2)
    )

    assert metrics["objective_value"] == pytest.approx(
        expected
    )


def test_summary_objective_excludes_performance_offset():
    trajectory = simulate(
        [0, 1, 2],
        [20, 40, 40],
        athlete_parameters("athlete_1"),
        {
            **INITIAL_STATE,
            "performance_offset": 100.0,
        },
        SETTINGS,
    )

    metrics = summarize(
        trajectory, OBJECTIVE, BOUNDS, SETTINGS
    )

    expected = (
        trajectory["performance"][-1]
        - 100.0
        - 0.0003 * (20**2 + 40**2)
    )

    assert metrics["objective_value"] == pytest.approx(
        expected
    )


def test_summary_daily_change():
    trajectory = make_trajectory(
        [40, 50, 90, 70, 70]
    )

    metrics = summarize(
        trajectory, OBJECTIVE, BOUNDS, SETTINGS
    )

    assert metrics["max_daily_load_change"] == 40.0


def test_summary_bound_violations():
    trajectory = make_trajectory([10, 90, 90])

    bounds = {
        "lower": 20,
        "upper": 80,
    }

    metrics = summarize(
        trajectory, OBJECTIVE, bounds, SETTINGS
    )

    assert metrics["lower_bound_violation"] == 10.0
    assert metrics["upper_bound_violation"] == 10.0
    assert metrics["max_bound_violation"] == 10.0


def test_summary_ignores_unused_terminal_load():
    trajectory = make_trajectory([30, 30, 100])

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        {"lower": 20, "upper": 80},
        SETTINGS,
    )

    assert metrics["max_daily_load_change"] == 0.0
    assert metrics["max_bound_violation"] == 0.0
    assert metrics["cumulative_load"] == 60.0


@pytest.mark.parametrize(
    "control", ["left", "right", "linear"]
)
def test_summary_control_representations(control):
    settings = {
        **SETTINGS,
        "control": control,
    }

    trajectory = make_trajectory(
        [20, 50, 80],
        control=control,
    )

    metrics = summarize(
        trajectory, OBJECTIVE, BOUNDS, settings
    )

    expected = load_integrals(
        trajectory["time"],
        trajectory["training_load"],
        control,
    )

    assert metrics["cumulative_load"] == pytest.approx(
        expected[0]
    )

    assert metrics["squared_load_integral"] == pytest.approx(
        expected[1]
    )


def test_summary_non_daily_grid():
    trajectory = make_trajectory(
        [20, 50, 50],
        time=[0, 0.5, 2],
    )

    metrics = summarize(
        trajectory, OBJECTIVE, BOUNDS, SETTINGS
    )

    assert metrics["max_daily_load_change"] is None


def test_summary_invalid_objective():
    trajectory = make_trajectory([50, 50])

    with pytest.raises(ValueError):
        summarize(
            trajectory,
            {**OBJECTIVE, "A": -1},
            BOUNDS,
            SETTINGS,
        )


def test_summary_invalid_bounds():
    trajectory = make_trajectory([50, 50])

    with pytest.raises(ValueError):
        summarize(
            trajectory,
            OBJECTIVE,
            {"lower": 80, "upper": 20},
            SETTINGS,
        )


def test_summary_mismatched_settings():
    trajectory = make_trajectory([50, 50])

    with pytest.raises(ValueError):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            {**SETTINGS, "control": "right"},
        )


def test_summary_nonmutation():
    trajectory = make_trajectory([20, 40, 60])

    original = {
        key: value.copy()
        for key, value in trajectory.items()
        if isinstance(value, np.ndarray)
    }

    summarize(
        trajectory, OBJECTIVE, BOUNDS, SETTINGS
    )

    for key, value in original.items():
        np.testing.assert_array_equal(
            trajectory[key], value
        )



def test_summary_unknown_constraints():
    trajectory = make_trajectory([50, 50])

    with pytest.raises(ValueError):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            SETTINGS,
            constraints={"unknown_constraint": 1500},
        )


# Maximum fatigue constraint tests.


@pytest.mark.parametrize("margin", [0.0, 20.0, -20.0])
def test_fatigue_ceiling(margin):
    trajectory = make_trajectory(
        np.full(129, 100.0)
    )

    peak = float(np.max(trajectory["fatigue"]))
    limit = peak + margin

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={"max_fatigue": limit},
    )

    assert metrics["fatigue_limit"] == pytest.approx(
        limit
    )

    assert metrics["max_fatigue_violation"] == pytest.approx(
        max(0.0, -margin)
    )


@pytest.mark.parametrize("constraints", [None, {}])
def test_fatigue_ceiling_inactive(constraints):
    trajectory = make_trajectory([50, 50, 50])

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints=constraints,
    )

    assert metrics["fatigue_limit"] is None
    assert metrics["max_fatigue_violation"] is None


def test_fatigue_ceiling_uses_peak_not_final_state():
    load = np.r_[
        np.full(100, 100.0),
        np.zeros(29),
    ]

    trajectory = make_trajectory(load)

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={"max_fatigue": 1500.0},
    )

    assert metrics["final_fatigue"] < 1500.0
    assert metrics["max_fatigue"] > 1500.0
    assert metrics["max_fatigue_violation"] > 0.0


def test_fatigue_ceiling_includes_initial_state():
    trajectory = simulate(
        [0, 1, 2],
        [0, 0, 0],
        athlete_parameters("athlete_1"),
        {
            **INITIAL_STATE,
            "fatigue": 1800.0,
        },
        SETTINGS,
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={"max_fatigue": 1500.0},
    )

    assert metrics["max_fatigue"] == 1800.0
    assert metrics["max_fatigue_violation"] == 300.0


def test_fatigue_ceiling_rejects_linear_control():
    trajectory = make_trajectory(
        [20, 80, 20],
        control="linear",
    )

    settings = {
        **SETTINGS,
        "control": "linear",
    }

    with pytest.raises(ValueError):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            settings,
            constraints={"max_fatigue": 1500.0},
        )


@pytest.mark.parametrize("invalid_limit", [
    -1.0,
    np.nan,
    np.inf,
    True,
    "1500",
    [1500],
])
def test_invalid_fatigue_ceiling(invalid_limit):
    trajectory = make_trajectory([50, 50])

    with pytest.raises(ValueError):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            SETTINGS,
            constraints={
                "max_fatigue": invalid_limit,
            },
        )


def test_fatigue_ceiling_right_held_control():
    trajectory = make_trajectory(
        [0, 100, 100],
        control="right",
    )

    settings = {
        **SETTINGS,
        "control": "right",
    }

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        settings,
        constraints={"max_fatigue": 100.0},
    )

    expected = max(
        0.0,
        float(np.max(trajectory["fatigue"])) - 100.0,
    )

    assert metrics["max_fatigue_violation"] == pytest.approx(
        expected
    )


def test_invalid_constraints_type():
    trajectory = make_trajectory([50, 50])

    with pytest.raises(ValueError):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            SETTINGS,
            constraints=[],
        )


def test_zero_fatigue_ceiling():
    trajectory = make_trajectory([0, 0, 0])

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={"max_fatigue": 0.0},
    )

    assert metrics["max_fatigue_violation"] == 0.0


# Prescribed recovery-day constraint tests.


def test_recovery_constraint_satisfied():
    trajectory = make_trajectory(
        [80, 60, 20, 80, 10, 10]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "recovery_days": [3, 5],
            "recovery_max_load": 20,
        },
    )

    assert metrics["max_recovery_violation"] == 0.0
    assert metrics["recovery_days_violated"] == []
    assert metrics["recovery_day_count"] == 2


def test_recovery_constraint_violations():
    trajectory = make_trajectory(
        [80, 60, 50, 80, 40, 40]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "recovery_days": [3, 5],
            "recovery_max_load": 20,
        },
    )

    assert metrics["max_recovery_violation"] == 30.0
    assert metrics["recovery_days_violated"] == [3, 5]


def test_recovery_constraint_inactive():
    trajectory = make_trajectory([50, 50, 50])

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
    )

    assert metrics["recovery_days"] is None
    assert metrics["recovery_max_load"] is None
    assert metrics["recovery_day_count"] is None
    assert metrics["max_recovery_violation"] is None
    assert metrics["recovery_days_violated"] is None


def test_complete_rest_day():
    trajectory = make_trajectory(
        [80, 0, 80, 80]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "recovery_days": [2],
            "recovery_max_load": 0,
        },
    )

    assert metrics["max_recovery_violation"] == 0.0


def test_recovery_last_effective_interval():
    trajectory = make_trajectory(
        [80, 80, 10, 100]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "recovery_days": [3],
            "recovery_max_load": 20,
        },
    )

    assert metrics["max_recovery_violation"] == 0.0


def test_recovery_right_held_control():
    trajectory = make_trajectory(
        [100, 10, 80, 20],
        control="right",
    )

    settings = {
        **SETTINGS,
        "control": "right",
    }

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        settings,
        constraints={
            "recovery_days": [1, 3],
            "recovery_max_load": 20,
        },
    )

    assert metrics["max_recovery_violation"] == 0.0


def test_combined_fatigue_and_recovery_constraints():
    trajectory = make_trajectory(
        np.full(129, 100.0)
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "max_fatigue": 1500,
            "recovery_days": list(range(7, 129, 7)),
            "recovery_max_load": 20,
        },
    )

    assert metrics["max_fatigue_violation"] > 0.0
    assert metrics["max_recovery_violation"] == 80.0
    assert metrics["recovery_day_count"] == 18
    assert len(metrics["recovery_days_violated"]) == 18


def test_recovery_rejects_conflicting_bounds():
    trajectory = make_trajectory(
        [50, 50, 50]
    )

    with pytest.raises(ValueError, match="conflicts"):
        summarize(
            trajectory,
            OBJECTIVE,
            {"lower": 40, "upper": 100},
            SETTINGS,
            constraints={
                "recovery_days": [1],
                "recovery_max_load": 20,
            },
        )


def test_recovery_rejects_non_daily_grid():
    trajectory = make_trajectory(
        [20, 50, 50],
        time=[0, 0.5, 2],
    )

    with pytest.raises(ValueError, match="daily"):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            SETTINGS,
            constraints={
                "recovery_days": [1],
                "recovery_max_load": 20,
            },
        )


def test_recovery_rejects_linear_control():
    trajectory = make_trajectory(
        [20, 50, 20],
        control="linear",
    )

    settings = {
        **SETTINGS,
        "control": "linear",
    }

    with pytest.raises(ValueError, match="held controls"):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            settings,
            constraints={
                "recovery_days": [1],
                "recovery_max_load": 20,
            },
        )


@pytest.mark.parametrize("constraints", [
    {"recovery_days": [1]},
    {"recovery_max_load": 20},
    {"recovery_days": [], "recovery_max_load": 20},
    {"recovery_days": [0], "recovery_max_load": 20},
    {"recovery_days": [3], "recovery_max_load": 20},
    {"recovery_days": [1, 1], "recovery_max_load": 20},
    {"recovery_days": [1.5], "recovery_max_load": 20},
    {"recovery_days": [True], "recovery_max_load": 20},
    {"recovery_days": "1", "recovery_max_load": 20},
    {"recovery_days": [1], "recovery_max_load": -1},
    {"recovery_days": [1], "recovery_max_load": 101},
    {"recovery_days": [1], "recovery_max_load": np.nan},
    {"recovery_days": [1], "recovery_max_load": np.inf},
    {"recovery_days": [1], "recovery_max_load": True},
])
def test_invalid_recovery_constraints(constraints):
    trajectory = make_trajectory(
        [50, 50, 50]
    )

    with pytest.raises(ValueError):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            SETTINGS,
            constraints=constraints,
        )


def test_recovery_constraints_nonmutation():
    trajectory = make_trajectory(
        [20, 50, 80, 80]
    )

    constraints = {
        "recovery_days": [3, 1],
        "recovery_max_load": 20,
    }

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints=constraints,
    )

    assert constraints["recovery_days"] == [3, 1]
    assert metrics["recovery_days"] == [1, 3]
    assert metrics["recovery_days_violated"] == [3]

# Daily training load-change constraint tests.


def test_daily_change_constraint_satisfied():
    trajectory = make_trajectory(
        [40, 50, 70, 60, 60]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "max_daily_load_change": 20,
        },
    )

    assert metrics["max_daily_load_change"] == 20.0
    assert metrics["daily_load_change_limit"] == 20.0
    assert metrics["max_daily_load_change_violation"] == 0.0
    assert metrics["daily_load_change_days_violated"] == []


def test_daily_change_constraint_violations():
    trajectory = make_trajectory(
        [40, 50, 90, 70, 60, 30, 20, 20]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "max_daily_load_change": 20,
        },
    )

    assert metrics["max_daily_load_change"] == 40.0

    assert (
        metrics["max_daily_load_change_violation"]
        == 20.0
    )

    assert (
        metrics["daily_load_change_days_violated"]
        == [3, 6]
    )


def test_daily_change_constraint_inactive():
    trajectory = make_trajectory(
        [20, 80, 80]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
    )

    assert metrics["max_daily_load_change"] == 60.0
    assert metrics["daily_load_change_limit"] is None
    assert metrics["max_daily_load_change_violation"] is None

    assert (
        metrics["daily_load_change_days_violated"]
        is None
    )


def test_daily_change_zero_limit():
    trajectory = make_trajectory(
        [50, 50, 50, 50]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "max_daily_load_change": 0,
        },
    )

    assert metrics["max_daily_load_change_violation"] == 0.0


def test_daily_change_zero_limit_violated():
    trajectory = make_trajectory(
        [50, 60, 60]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "max_daily_load_change": 0,
        },
    )

    assert metrics["max_daily_load_change_violation"] == 10.0

    assert (
        metrics["daily_load_change_days_violated"]
        == [2]
    )


def test_daily_change_single_interval():
    trajectory = make_trajectory(
        [50, 100]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "max_daily_load_change": 10,
        },
    )

    assert metrics["max_daily_load_change"] == 0.0
    assert metrics["max_daily_load_change_violation"] == 0.0
    assert metrics["daily_load_change_days_violated"] == []


def test_daily_change_ignores_terminal_control():
    trajectory = make_trajectory(
        [20, 30, 40, 100]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "max_daily_load_change": 10,
        },
    )

    assert metrics["max_daily_load_change"] == 10.0
    assert metrics["max_daily_load_change_violation"] == 0.0


def test_daily_change_right_held_control():
    trajectory = make_trajectory(
        [100, 20, 30, 50],
        control="right",
    )

    settings = {
        **SETTINGS,
        "control": "right",
    }

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        settings,
        constraints={
            "max_daily_load_change": 10,
        },
    )

    assert metrics["max_daily_load_change"] == 20.0
    assert metrics["max_daily_load_change_violation"] == 10.0

    assert (
        metrics["daily_load_change_days_violated"]
        == [3]
    )


def test_daily_change_rejects_non_daily_grid():
    trajectory = make_trajectory(
        [20, 50, 50],
        time=[0, 0.5, 2],
    )

    with pytest.raises(ValueError, match="daily time grid"):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            SETTINGS,
            constraints={
                "max_daily_load_change": 20,
            },
        )


def test_daily_change_rejects_linear_control():
    trajectory = make_trajectory(
        [20, 50, 20],
        control="linear",
    )

    settings = {
        **SETTINGS,
        "control": "linear",
    }

    with pytest.raises(ValueError, match="held controls"):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            settings,
            constraints={
                "max_daily_load_change": 20,
            },
        )


@pytest.mark.parametrize("invalid_limit", [
    -1,
    101,
    np.nan,
    np.inf,
    True,
    "20",
    [20],
    20j,
])
def test_invalid_daily_change_limit(invalid_limit):
    trajectory = make_trajectory(
        [50, 50, 50]
    )

    with pytest.raises(ValueError):
        summarize(
            trajectory,
            OBJECTIVE,
            BOUNDS,
            SETTINGS,
            constraints={
                "max_daily_load_change": invalid_limit,
            },
        )


def test_daily_change_maximum_limit():
    trajectory = make_trajectory(
        [0, 100, 0, 0]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "max_daily_load_change": 100,
        },
    )

    assert metrics["max_daily_load_change"] == 100.0
    assert metrics["max_daily_load_change_violation"] == 0.0


def test_all_constraints_combined():
    trajectory = make_trajectory(
        [100, 100, 50, 100, 10, 10]
    )

    constraints = {
        "max_fatigue": 100,
        "recovery_days": [3, 5],
        "recovery_max_load": 20,
        "max_daily_load_change": 20,
    }

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints=constraints,
    )

    assert metrics["max_bound_violation"] == 0.0
    assert metrics["max_fatigue_violation"] > 0.0
    assert metrics["max_recovery_violation"] == 30.0
    assert metrics["recovery_days_violated"] == [3]

    assert metrics["max_daily_load_change"] == 90.0

    assert (
        metrics["max_daily_load_change_violation"]
        == 70.0
    )

    assert (
        metrics["daily_load_change_days_violated"]
        == [3, 4, 5]
    )


def test_all_constraints_satisfied():
    trajectory = make_trajectory(
        [20, 40, 20, 40, 20, 20]
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints={
            "max_fatigue": 1000,
            "recovery_days": [3, 5],
            "recovery_max_load": 20,
            "max_daily_load_change": 20,
        },
    )

    assert metrics["max_bound_violation"] == 0.0
    assert metrics["max_fatigue_violation"] == 0.0
    assert metrics["max_recovery_violation"] == 0.0
    assert metrics["max_daily_load_change_violation"] == 0.0


def test_daily_change_constraints_nonmutation():
    trajectory = make_trajectory(
        [40, 60, 80, 80]
    )

    constraints = {
        "max_daily_load_change": 20,
    }

    original_load = trajectory["training_load"].copy()
    original_constraints = constraints.copy()

    summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints=constraints,
    )

    np.testing.assert_array_equal(
        trajectory["training_load"],
        original_load,
    )

    assert constraints == original_constraints
