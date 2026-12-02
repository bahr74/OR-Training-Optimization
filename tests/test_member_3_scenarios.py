
"""Tests for Member 3's experimental scenario design."""

import json

from collections import Counter

import numpy as np
import pytest

from src.model import athlete_parameters

from src.improvement import build_discrete_problem

from scripts.member_3_validation import (
    TIME,
    INITIAL_STATE,
    SETTINGS,
)

from scripts.member_3_scenarios import (
    ATHLETES,
    build_scenarios,
    export_catalog,
)


def test_scenario_count_and_unique_ids():

    scenarios = build_scenarios()

    assert len(scenarios) == 40

    ids = [
        scenario["scenario_id"]
        for scenario in scenarios
    ]

    assert len(set(ids)) == 40


@pytest.mark.parametrize("athlete_id", ATHLETES)
def test_scenario_family_counts(athlete_id):

    scenarios = [
        scenario
        for scenario in build_scenarios()
        if scenario["athlete_id"] == athlete_id
    ]

    counts = Counter(
        scenario["family"]
        for scenario in scenarios
    )

    assert counts == {
        "baseline": 3,
        "fatigue_sensitivity": 4,
        "recovery_sensitivity": 4,
        "daily_change_sensitivity": 3,
        "combined": 2,
        "penalty_sensitivity": 4,
    }

    assert sum(
        scenario["primary"]
        for scenario in scenarios
    ) == 4


def test_matched_comparison_references():

    scenarios = build_scenarios()

    lookup = {
        scenario["scenario_id"]: scenario
        for scenario in scenarios
    }

    for scenario in scenarios:

        if not scenario["constraints"]:
            assert scenario["reference_id"] is None
            continue

        reference = lookup[
            scenario["reference_id"]
        ]

        assert reference["method"] == "SLSQP"
        assert reference["constraints"] == {}

        for field in (
            "athlete_id",
            "objective",
            "bounds",
        ):
            assert (
                reference[field]
                == scenario[field]
            )


@pytest.mark.parametrize(
    "family, expected_keys",
    [
        (
            "fatigue_sensitivity",
            {"max_fatigue"},
        ),
        (
            "recovery_sensitivity",
            {
                "recovery_days",
                "recovery_max_load",
            },
        ),
        (
            "daily_change_sensitivity",
            {"max_daily_load_change"},
        ),
    ],
)
def test_single_constraint_isolation(
    family,
    expected_keys,
):

    scenarios = [
        scenario
        for scenario in build_scenarios()
        if scenario["family"] == family
    ]

    assert scenarios

    for scenario in scenarios:

        assert (
            set(scenario["constraints"])
            == expected_keys
        )

        assert scenario["objective"]["A"] == 0.0003


@pytest.mark.parametrize(
    "athlete_id, expected_fatigue",
    [
        ("athlete_1", 1600.0),
        ("athlete_2", 800.0),
    ],
)
def test_primary_combined_configuration(
    athlete_id,
    expected_fatigue,
):

    scenarios = {
        scenario["scenario_id"]: scenario
        for scenario in build_scenarios()
    }

    scenario = scenarios[
        f"{athlete_id}_combined_moderate"
    ]

    constraints = scenario["constraints"]

    assert scenario["primary"]

    assert (
        constraints["max_fatigue"]
        == pytest.approx(expected_fatigue)
    )

    assert constraints["recovery_max_load"] == 20.0

    assert (
        constraints["max_daily_load_change"]
        == 30.0
    )

    assert (
        constraints["recovery_days"]
        == list(range(7, 129, 7))
    )

    assert len(constraints["recovery_days"]) == 18


def test_catalog_export(tmp_path):

    path = export_catalog(
        tmp_path / "scenario_catalog.json"
    )

    assert path.is_file()

    with path.open(
        encoding="utf-8"
    ) as file:

        catalog = json.load(file)

    assert len(catalog["scenarios"]) == 40

    assert (
        catalog["scenarios"]
        == build_scenarios()
    )

    assert len(catalog["time_grid_days"]) == 129

    assert catalog["design_status"] == "exploratory"


def test_scenario_configuration_independence():

    first = build_scenarios()
    second = build_scenarios()

    first[0]["bounds"]["upper"] = 50.0

    first[0]["objective"]["A"] = 10.0

    assert second[0]["bounds"]["upper"] == 100.0

    assert second[0]["objective"]["A"] == 0.0003

    assert first[1]["bounds"]["upper"] == 100.0


def test_all_scenarios_have_feasible_minimum_load():

    for scenario in build_scenarios():

        problem = build_discrete_problem(
            TIME,
            athlete_parameters(
                scenario["athlete_id"]
            ),
            INITIAL_STATE,
            scenario["objective"],
            scenario["bounds"],
            scenario["constraints"],
            SETTINGS,
        )

        minimum_load = problem["lower_bounds"]

        assert np.all(
            minimum_load
            <= problem["upper_bounds"]
        ), scenario["scenario_id"]

        residual = (
            problem["constraint_matrix"]
            @ minimum_load
            - problem["constraint_upper"]
        )

        assert np.all(
            residual <= 1e-10
        ), scenario["scenario_id"]
