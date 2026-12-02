
"""Cross-method validation of Member 3's SLSQP solver."""

import numpy as np
import pytest

from src.model import athlete_parameters
from src.improvement import solve_improved
from src.evaluation import summarize

from scripts.member_3_validation import (
    TIME,
    INITIAL_STATE,
    SETTINGS,
    OBJECTIVE_DEFINITION,
    SLSQP_OPTIONS,
    SCENARIOS,
    analytical_reference,
    validate_box_case,
)


@pytest.mark.parametrize(
    "scenario",
    SCENARIOS,
    ids=[scenario[0] for scenario in SCENARIOS],
)
def test_original_problem_solver_agreement(scenario):
    """Validate both solvers against the analytical optimum."""

    row = validate_box_case(scenario)

    assert row["fbsm_converged"], row
    assert row["slsqp_converged"], row

    assert row["fbsm_passed"], row
    assert row["slsqp_passed"], row

    assert row["validation_passed"], row


@pytest.mark.parametrize(
    "athlete_id",
    ["athlete_1", "athlete_2"],
)
def test_constrained_objective_tradeoff(athlete_id):
    """Additional constraints cannot improve the original optimum."""

    parameters = athlete_parameters(athlete_id)

    objective = {
        "A": 0.0003,
        "definition": OBJECTIVE_DEFINITION,
    }

    bounds = {
        "lower": 0.0,
        "upper": 100.0,
    }

    reference, reference_metrics = analytical_reference(
        TIME,
        parameters,
        objective,
        bounds,
    )

    # Athlete-specific experimental fatigue ceiling.
    fatigue_limit = (
        0.8
        * parameters["tau2"]
        * parameters["k2"]
        * bounds["upper"]
    )

    constraints = {
        "max_fatigue": fatigue_limit,
        "recovery_days": list(range(7, 129, 7)),
        "recovery_max_load": 20.0,
        "max_daily_load_change": 30.0,
    }

    result = solve_improved(
        TIME,
        parameters,
        INITIAL_STATE,
        objective,
        bounds,
        constraints,
        SETTINGS,
        SLSQP_OPTIONS,
    )

    assert result["converged"], result["diagnostics"]

    # Verify every active constraint independently.
    metrics = summarize(
        result["trajectory"],
        objective,
        bounds,
        SETTINGS,
        constraints,
    )

    assert metrics["max_bound_violation"] <= 1e-6

    assert metrics["max_fatigue_violation"] <= 1e-6

    assert metrics["max_recovery_violation"] <= 1e-6

    assert (
        metrics["max_daily_load_change_violation"]
        <= 1e-6
    )

    # A restricted feasible region cannot provide
    # a larger maximum of the same objective.
    assert (
        result["objective_value"]
        <= reference_metrics["objective_value"] + 1e-5
    )

    # Evaluate the original optimal schedule against
    # the proposed additional constraints.
    original_metrics = summarize(
        reference,
        objective,
        bounds,
        SETTINGS,
        constraints,
    )

    # At least one proposed restriction must
    # exclude the original optimal schedule.
    assert (
        original_metrics["max_fatigue_violation"] > 1e-6
        or original_metrics["max_recovery_violation"] > 1e-6
        or original_metrics[
            "max_daily_load_change_violation"
        ] > 1e-6
    )

    # The excluded original optimum has a strictly
    # higher objective than the constrained optimum.
    assert (
        result["objective_value"]
        < reference_metrics["objective_value"] - 1e-5
    )
