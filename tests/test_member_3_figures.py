
"""Tests for research figure generation and result exports."""

import pandas as pd

from scripts.member_3_figures import (
    load_results,
    export_primary_table,
    generate_figures,
)


def test_load_recorded_results():

    data = load_results()

    assert len(data["summary"]) == 40

    assert len(data["trajectories"]) == 5160

    assert len(data["tradeoffs"]) == 36

    assert len(data["validation"]) == 24

    assert (
        data["manifest"]["accepted_scenarios"]
        == 40
    )


def test_primary_table_export(tmp_path):

    data = load_results()

    path = export_primary_table(
        data,
        tmp_path / "primary_results.csv",
    )

    table = pd.read_csv(path)

    assert len(table) == 10

    assert table["scenario_id"].is_unique

    assert set(table["athlete_id"]) == {
        "athlete_1",
        "athlete_2",
    }

    assert "final_performance" in table.columns

    assert "max_fatigue" in table.columns

    assert "training_efficiency" in table.columns


def test_generate_research_figures(tmp_path):

    data = load_results()

    # Lower resolution for faster automated tests.
    paths = generate_figures(
        data,
        tmp_path,
        dpi=72,
    )

    assert len(paths) == 18

    assert len(set(paths)) == 18

    assert sum(
        path.suffix == ".png"
        for path in paths
    ) == 9

    assert sum(
        path.suffix == ".svg"
        for path in paths
    ) == 9

    for path in paths:

        assert path.is_file()

        assert path.stat().st_size > 0
