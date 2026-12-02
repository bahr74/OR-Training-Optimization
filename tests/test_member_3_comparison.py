
"""Tests for mathematically matched result comparisons."""

from copy import deepcopy

import numpy as np
import pytest

from src.model import athlete_parameters
from src.improvement import solve_improved
from src.evaluation import compare

from scripts.member_3_validation import (
    INITIAL_STATE,
    SETTINGS,
    OBJECTIVE_DEFINITION,
    SLSQP_OPTIONS,
)


def make_result(constraints=None):

    return solve_improved(
        np.arange(11, dtype=float),

        athlete_parameters("athlete_1"),

        INITIAL_STATE,

        {
            "A": 0.0003,
            "definition": OBJECTIVE_DEFINITION,
        },

        {
            "lower": 0.0,
            "upper": 100.0,
        },

        constraints,

        SETTINGS,

        SLSQP_OPTIONS,
    )


def make_plan(
    kind="solver_only",
    candidate_constraints=None,
):

    return {
        "kind": kind,
        "reference_constraints": {},

        "candidate_constraints": (
            candidate_constraints
            if candidate_constraints is not None
            else {}
        ),

        "load_tolerance": 1e-6,
        "fatigue_tolerance": 1e-6,
        "objective_tolerance": 1e-5,
    }


def test_identical_result_comparison():

    result = make_result()

    comparison = compare(
        result,
        result,
        make_plan(),
    )

    assert (
        comparison["comparison_status"]
        == "comparable"
    )

    assert comparison["objective_check_passed"]

    assert (
        comparison["absolute_changes"]["objective_value"]
        == 0.0
    )


def test_mismatched_objective_rejected():

    reference = make_result()
    candidate = deepcopy(reference)

    candidate["metadata"]["objective"]["A"] = 0.001

    with pytest.raises(
        ValueError,
        match="objective",
    ):
        compare(
            reference,
            candidate,
            make_plan(),
        )


def test_mismatched_parameters_rejected():

    reference = make_result()
    candidate = deepcopy(reference)

    candidate["metadata"]["parameters"]["tau1"] = 30.0

    with pytest.raises(
        ValueError,
        match="parameters",
    ):
        compare(
            reference,
            candidate,
            make_plan(),
        )


def test_nonconverged_result_excluded():

    reference = make_result()
    candidate = deepcopy(reference)

    candidate["converged"] = False
    candidate["status"] = "maximum_iterations_reached"

    comparison = compare(
        reference,
        candidate,
        make_plan(),
    )

    assert (
        comparison["comparison_status"]
        == "unavailable"
    )

    assert (
        comparison["absolute_changes"]["objective_value"]
        is None
    )


def test_solver_only_constraint_mismatch_rejected():

    reference = make_result()

    with pytest.raises(
        ValueError,
        match="identical constraints",
    ):
        compare(
            reference,
            reference,
            make_plan(
                candidate_constraints={
                    "max_fatigue": 100.0,
                },
            ),
        )


def test_constraint_change_comparison():

    reference = solve_improved(
        np.arange(41, dtype=float),
        athlete_parameters("athlete_1"),
        INITIAL_STATE,

        {
            "A": 0.0003,
            "definition": OBJECTIVE_DEFINITION,
        },

        {
            "lower": 0.0,
            "upper": 100.0,
        },

        {},
        SETTINGS,
        SLSQP_OPTIONS,
    )

    constraints = {
        "max_fatigue": 100.0,
    }

    candidate = solve_improved(
        np.arange(41, dtype=float),
        athlete_parameters("athlete_1"),
        INITIAL_STATE,
        reference["metadata"]["objective"],

        {
            "lower": 0.0,
            "upper": 100.0,
        },

        constraints,
        SETTINGS,
        SLSQP_OPTIONS,
    )

    comparison = compare(
        reference,
        candidate,
        make_plan(
            "constraint_change",
            constraints,
        ),
    )

    assert (
        comparison["comparison_status"]
        == "comparable"
    )

    assert comparison["objective_check_passed"]

    assert (
        comparison[
            "reference_under_candidate_constraints"
        ]["max_fatigue_violation"]
        > 0
    )

    assert (
        comparison["absolute_changes"]["objective_value"]
        < 0
    )
