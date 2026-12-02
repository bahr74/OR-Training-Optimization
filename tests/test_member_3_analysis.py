
"""Integration tests for the comparative experiment runner."""

from scripts.member_3_scenarios import build_scenarios

from scripts.member_3_analysis import (
    run_scenario,
    result_accepted,
    summary_row,
    trajectory_rows,
    violation_rows,
    make_comparison_row,
)


def scenario_lookup():

    return {
        scenario["scenario_id"]: scenario
        for scenario in build_scenarios()
    }


def test_traditional_experiment():

    scenario = scenario_lookup()[
        "athlete_1_traditional"
    ]

    result = run_scenario(scenario)

    assert result_accepted(result)

    assert result["converged"] is None

    assert (
        result["status"]
        == "evaluated_prescribed"
    )

    rows = trajectory_rows(
        scenario,
        result,
    )

    assert len(rows) == 129

    assert sum(
        row["effective_interval"]
        for row in rows
    ) == 128

    summary = summary_row(
        scenario,
        result,
    )

    assert summary["accepted"]

    assert summary["cumulative_load"] == 12485.0


def test_constrained_experiment():

    scenario = scenario_lookup()[
        "athlete_1_combined_moderate"
    ]

    result = run_scenario(scenario)

    assert result_accepted(result), result["diagnostics"]

    rows = violation_rows(
        scenario,
        result,
    )

    assert len(rows) == 4

    assert all(
        row["active"]
        for row in rows
    )

    assert all(
        row["constraint_status"] == "satisfied"
        for row in rows
    )


def test_primary_comparison_export():

    lookup = scenario_lookup()

    reference = lookup[
        "athlete_1_fbsm_original"
    ]

    candidate = lookup[
        "athlete_1_combined_moderate"
    ]

    results = {
        reference["scenario_id"]: run_scenario(
            reference
        ),

        candidate["scenario_id"]: run_scenario(
            candidate
        ),
    }

    row = make_comparison_row(
        reference,
        candidate,
        results,
        "constraint_change",
    )

    assert (
        row["comparison_status"]
        == "comparable"
    )

    assert row["objective_check_passed"]

    assert row["delta_objective_value"] < 0

    assert (
        row[
            "reference_under_candidate_max_recovery_violation"
        ] > 0
    )


def test_execution_failure_is_retained():

    scenario = scenario_lookup()[
        "athlete_1_slsqp_original"
    ]

    scenario["method"] = "invalid_method"

    result = run_scenario(scenario)

    assert result["status"] == "execution_error"

    assert not result_accepted(result)

    assert result["trajectory"] is None

    assert result["metrics"] is None

    row = summary_row(
        scenario,
        result,
    )

    assert not row["accepted"]

    assert row["final_performance"] is None
