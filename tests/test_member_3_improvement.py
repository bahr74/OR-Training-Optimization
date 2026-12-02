
"""Tests for Member 3's discrete optimization mathematics."""

import numpy as np
import pytest

from src.model import athlete_parameters, simulate

from src.evaluation import summarize

from src.improvement import (
    build_discrete_problem,
    objective_value_and_gradient,
)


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


def make_problem(
    time,
    athlete="athlete_1",
    constraints=None,
    initial_state=None,
    settings=None,
):
    """Construct a discrete test problem."""

    if initial_state is None:
        initial_state = INITIAL_STATE

    if settings is None:
        settings = SETTINGS

    return build_discrete_problem(
        time,
        athlete_parameters(athlete),
        initial_state,
        OBJECTIVE,
        BOUNDS,
        constraints,
        settings,
    )


@pytest.mark.parametrize(
    "athlete",
    ["athlete_1", "athlete_2"],
)
@pytest.mark.parametrize(
    "time",
    [
        np.arange(129, dtype=float),
        np.array([0, 0.25, 1.75, 4.0]),
    ],
)
def test_state_response_and_objective(athlete, time):
    initial_state = {
        "fitness": 120.0,
        "fatigue": 80.0,
        "performance_offset": 50.0,
    }

    problem = make_problem(
        time,
        athlete=athlete,
        initial_state=initial_state,
    )

    rng = np.random.default_rng(42)

    load = rng.uniform(
        0,
        100,
        problem["n_variables"],
    )

    # Independently simulate using Member 1's model.
    trajectory = simulate(
        time,
        np.r_[load, load[-1]],
        athlete_parameters(athlete),
        initial_state,
        SETTINGS,
    )

    matrix_fitness = (
        problem["fitness_offset"]
        + problem["fitness_matrix"] @ load
    )

    matrix_fatigue = (
        problem["fatigue_offset"]
        + problem["fatigue_matrix"] @ load
    )

    np.testing.assert_allclose(
        matrix_fitness,
        trajectory["fitness"],
        rtol=1e-11,
        atol=1e-10,
    )

    np.testing.assert_allclose(
        matrix_fatigue,
        trajectory["fatigue"],
        rtol=1e-11,
        atol=1e-10,
    )

    value, gradient = (
        objective_value_and_gradient(
            problem,
            load,
        )
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
    )

    assert value == pytest.approx(
        metrics["objective_value"],
        rel=1e-10,
        abs=1e-10,
    )

    assert gradient.shape == load.shape


def test_analytical_gradient():
    problem = make_problem(
        np.arange(11, dtype=float)
    )

    load = np.linspace(20, 80, 10)

    _, analytical = objective_value_and_gradient(
        problem,
        load,
    )

    # Independent central finite differences.
    epsilon = 1e-4
    numerical = np.zeros_like(load)

    for i in range(len(load)):

        positive = load.copy()
        negative = load.copy()

        positive[i] += epsilon
        negative[i] -= epsilon

        value_positive, _ = (
            objective_value_and_gradient(
                problem,
                positive,
            )
        )

        value_negative, _ = (
            objective_value_and_gradient(
                problem,
                negative,
            )
        )

        numerical[i] = (
            value_positive - value_negative
        ) / (2 * epsilon)

    np.testing.assert_allclose(
        analytical,
        numerical,
        rtol=1e-6,
        atol=1e-7,
    )


def test_combined_constraint_matrices():
    time = np.arange(6, dtype=float)

    constraints = {
        "max_fatigue": 100.0,
        "recovery_days": [3, 5],
        "recovery_max_load": 20.0,
        "max_daily_load_change": 20.0,
    }

    problem = make_problem(
        time,
        constraints=constraints,
    )

    load = np.array(
        [100, 100, 50, 100, 10],
        dtype=float,
    )

    trajectory = simulate(
        time,
        np.r_[load, load[-1]],
        athlete_parameters("athlete_1"),
        INITIAL_STATE,
        SETTINGS,
    )

    metrics = summarize(
        trajectory,
        OBJECTIVE,
        BOUNDS,
        SETTINGS,
        constraints,
    )

    residual = (
        problem["constraint_matrix"] @ load
        - problem["constraint_upper"]
    )

    # First six rows correspond to fatigue nodes.
    fatigue_residual = residual[:6]

    np.testing.assert_allclose(
        fatigue_residual,
        trajectory["fatigue"] - 100.0,
        atol=1e-10,
    )

    assert max(0.0, np.max(fatigue_residual)) == (
        pytest.approx(
            metrics["max_fatigue_violation"]
        )
    )

    # Remaining rows describe daily load changes.
    ramp_residual = residual[6:]

    assert max(0.0, np.max(ramp_residual)) == (
        pytest.approx(
            metrics["max_daily_load_change_violation"]
        )
    )

    np.testing.assert_array_equal(
        problem["upper_bounds"],
        [100, 100, 20, 100, 20],
    )

    recovery_violation = max(
        0.0,
        np.max(
            load - problem["upper_bounds"]
        ),
    )

    assert recovery_violation == pytest.approx(
        metrics["max_recovery_violation"]
    )

    assert problem["constraint_matrix"].shape == (
        14,
        5,
    )

    assert len(problem["constraint_labels"]) == 14


def test_initial_fatigue_constraint():
    problem = make_problem(
        [0, 1, 2],
        constraints={"max_fatigue": 1500},
        initial_state={
            **INITIAL_STATE,
            "fatigue": 1800,
        },
    )

    # No control can change the initial fatigue state.
    np.testing.assert_array_equal(
        problem["constraint_matrix"][0],
        [0.0, 0.0],
    )

    assert problem["constraint_upper"][0] == -300.0


def test_problem_without_extra_constraints():
    problem = make_problem(
        np.arange(129, dtype=float)
    )

    assert problem["n_variables"] == 128

    assert problem["fitness_matrix"].shape == (
        129,
        128,
    )

    assert problem["fatigue_matrix"].shape == (
        129,
        128,
    )

    assert problem["constraint_matrix"].shape == (
        0,
        128,
    )

    assert problem["constraint_upper"].size == 0

    np.testing.assert_array_equal(
        problem["lower_bounds"],
        np.zeros(128),
    )

    np.testing.assert_array_equal(
        problem["upper_bounds"],
        np.full(128, 100.0),
    )


def test_rejects_unsupported_control():
    with pytest.raises(
        ValueError,
        match="left-held",
    ):
        make_problem(
            [0, 1, 2],
            settings={
                **SETTINGS,
                "control": "linear",
            },
        )


@pytest.mark.parametrize(
    "invalid_load",
    [
        [20.0],
        [np.nan, 20.0],
        [[20.0, 30.0]],
    ],
)
def test_invalid_objective_decision_vector(
    invalid_load,
):
    problem = make_problem([0, 1, 2])

    with pytest.raises(ValueError):
        objective_value_and_gradient(
            problem,
            invalid_load,
        )
