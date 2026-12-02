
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

# Core SLSQP solver tests.

from src.improvement import solve_improved


SOLVER_OPTIONS = {
    "initial_control": 50.0,
    "max_iterations": 1000,
    "ftol": 1e-11,
    "load_tolerance": 1e-6,
    "fatigue_tolerance": 1e-6,
}


def run_solver(
    time=None,
    athlete="athlete_1",
    constraints=None,
    initial_state=None,
    bounds=None,
    options=None,
):
    """Run a configurable SLSQP test problem."""

    if time is None:
        time = np.arange(41, dtype=float)

    if initial_state is None:
        initial_state = INITIAL_STATE

    if bounds is None:
        bounds = BOUNDS

    if options is None:
        options = SOLVER_OPTIONS

    return solve_improved(
        time,
        athlete_parameters(athlete),
        initial_state,
        OBJECTIVE,
        bounds,
        constraints,
        SETTINGS,
        options,
    )


@pytest.mark.parametrize(
    "athlete",
    ["athlete_1", "athlete_2"],
)
def test_slsqp_original_box_problem(athlete):
    """Compare SLSQP against the exact discrete optimum."""

    time = np.arange(41, dtype=float)

    problem = make_problem(
        time,
        athlete=athlete,
    )

    result = run_solver(
        time=time,
        athlete=athlete,
    )

    assert result["converged"], result["diagnostics"]
    assert result["status"] == "converged"

    analytical_load = np.clip(
        problem["objective_linear"]
        / (
            2.0
            * OBJECTIVE["A"]
            * problem["intervals"]
        ),
        BOUNDS["lower"],
        BOUNDS["upper"],
    )

    actual_load = (
        result["trajectory"]["training_load"][:-1]
    )

    np.testing.assert_allclose(
        actual_load,
        analytical_load,
        rtol=0,
        atol=0.02,
    )

    analytical_objective, _ = (
        objective_value_and_gradient(
            problem,
            analytical_load,
        )
    )

    assert result["objective_value"] == pytest.approx(
        analytical_objective,
        abs=1e-6,
    )

    assert result["diagnostics"][
        "independently_feasible"
    ]

    assert result["diagnostics"][
        "objective_consistent"
    ]


def test_slsqp_all_constraints():
    constraints = {
        "max_fatigue": 120.0,
        "recovery_days": [7, 14, 21, 28, 35],
        "recovery_max_load": 20.0,
        "max_daily_load_change": 20.0,
    }

    result = run_solver(
        athlete="athlete_2",
        constraints=constraints,
    )

    assert result["converged"], result["diagnostics"]

    metrics = result["metrics"]

    assert metrics["max_bound_violation"] <= 1e-6

    assert metrics["max_fatigue_violation"] <= 1e-6

    assert metrics["max_recovery_violation"] <= 1e-6

    assert (
        metrics["max_daily_load_change_violation"]
        <= 1e-6
    )

    assert metrics["cumulative_load"] > 0

    assert result["objective_value"] >= -1e-8

    assert result["diagnostics"][
        "objective_discrepancy"
    ] <= 1e-8

    assert result["diagnostics"][
        "runtime_seconds"
    ] >= 0

    load = result["trajectory"]["training_load"]

    assert load[-1] == load[-2]


def test_slsqp_initial_fatigue_infeasible():
    result = run_solver(
        constraints={
            "max_fatigue": 1500.0,
        },
        initial_state={
            **INITIAL_STATE,
            "fatigue": 1800.0,
        },
    )

    assert not result["converged"]

    assert result["status"] == "infeasible_problem"

    assert result["trajectory"] is None
    assert result["metrics"] is None
    assert result["objective_value"] is None
    assert result["iterations"] == 0

    assert not result["diagnostics"]["solver_called"]

    assert (
        result["diagnostics"]["infeasibility_witness"][
            "max_fatigue_violation"
        ]
        == pytest.approx(300.0)
    )


def test_slsqp_minimum_load_infeasible():
    result = run_solver(
        bounds={
            "lower": 40.0,
            "upper": 100.0,
        },
        constraints={
            "max_fatigue": 10.0,
        },
    )

    assert not result["converged"]

    assert result["status"] == "infeasible_problem"

    assert not result["diagnostics"]["solver_called"]


def test_slsqp_fixed_load():
    result = run_solver(
        bounds={
            "lower": 25.0,
            "upper": 25.0,
        },
    )

    assert result["converged"], result["diagnostics"]

    assert result["iterations"] == 0

    assert not result["diagnostics"]["solver_called"]

    np.testing.assert_array_equal(
        result["trajectory"]["training_load"],
        np.full(41, 25.0),
    )


@pytest.mark.parametrize(
    "recovery_limit",
    [0.0, 20.0],
)
def test_slsqp_zero_daily_change(recovery_limit):
    result = run_solver(
        athlete="athlete_2",
        constraints={
            "recovery_days": [7, 14],
            "recovery_max_load": recovery_limit,
            "max_daily_load_change": 0.0,
        },
    )

    assert result["converged"], result["diagnostics"]

    load = result["trajectory"]["training_load"]

    np.testing.assert_allclose(
        load,
        np.full_like(load, load[0]),
        atol=1e-10,
        rtol=0,
    )

    assert load[0] <= recovery_limit + 1e-6

    assert result["diagnostics"][
        "constant_schedule_reduction"
    ]


def test_slsqp_iteration_limit():
    result = run_solver(
        options={
            **SOLVER_OPTIONS,
            "initial_control": 0.0,
            "max_iterations": 1,
        },
    )

    assert not result["converged"]

    assert result["status"] != "converged"

    assert result["trajectory"] is not None

    assert result["iterations"] <= 1

    assert result["diagnostics"][
        "trajectory_status"
    ] == "complete_for_last_nonconverged_iterate"


def test_slsqp_feasible_initialization_fallback():
    result = run_solver(
        constraints={
            "max_fatigue": 100.0,
        },
        options={
            **SOLVER_OPTIONS,
            "initial_control": 100.0,
        },
    )

    assert result["converged"], result["diagnostics"]

    assert result["diagnostics"]["initialization"] == (
        "minimum_load_feasible_fallback"
    )

    np.testing.assert_array_equal(
        result["diagnostics"]["initial_control_used"],
        np.zeros(40),
    )


@pytest.mark.parametrize(
    "invalid_options",
    [
        {"ftol": 0.0},
        {"load_tolerance": -1.0},
        {"fatigue_tolerance": np.nan},
        {"max_iterations": True},
        {"initial_control": 101.0},
        {"initial_control": [20.0, 30.0]},
    ],
)
def test_slsqp_invalid_options(invalid_options):

    with pytest.raises(ValueError):
        run_solver(
            options={
                **SOLVER_OPTIONS,
                **invalid_options,
            },
        )


def test_slsqp_nonmutation():
    constraints = {
        "max_fatigue": 500.0,
        "recovery_days": [14, 7],
        "recovery_max_load": 20.0,
        "max_daily_load_change": 30.0,
    }

    initial_control = np.full(40, 50.0)

    options = {
        **SOLVER_OPTIONS,
        "initial_control": initial_control,
    }

    result = run_solver(
        constraints=constraints,
        options=options,
    )

    assert result["converged"], result["diagnostics"]

    assert constraints["recovery_days"] == [14, 7]

    np.testing.assert_array_equal(
        initial_control,
        np.full(40, 50.0),
    )
