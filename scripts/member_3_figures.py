
"""Generate Member 3 research figures from recorded results.

No optimization is executed by this module.
"""

import json
import hashlib

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

TABLES_DIR = ROOT / "results" / "tables" / "member_3"

FIGURES_DIR = ROOT / "results" / "figures" / "member_3"

ATHLETES = ("athlete_1", "athlete_2")

ATHLETE_LABELS = {
    "athlete_1": "Athlete 1",
    "athlete_2": "Athlete 2",
}

COLORS = {
    "traditional": "#737373",
    "fbsm_original": "#2563a6",
    "slsqp_original": "#2563a6",
    "combined_moderate": "#008577",
    "combined_strict": "#b45309",
}

METHOD_LABELS = {
    "traditional": "Traditional",
    "fbsm_original": "Original FBSM",
    "slsqp_original": "Original SLSQP",
    "combined_moderate": "Combined moderate",
    "combined_strict": "Combined strict",
}

PRIMARY_METHODS = tuple(METHOD_LABELS)

INPUT_FILES = {
    "summary": "comparison_summary.csv",
    "trajectories": "comparison_trajectories.csv",
    "tradeoffs": "constraint_tradeoffs.csv",
    "validation": "solver_validation.csv",
}


def configure_style():
    """Configure consistent research figure styling."""

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 14,
        "axes.titlesize": 15,
        "axes.labelsize": 15,
        "xtick.labelsize": 13,
        "ytick.labelsize": 13,
        "legend.fontsize": 13,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.alpha": 0.2,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "svg.fonttype": "none",
    })


def load_results(tables_dir=TABLES_DIR):
    """Load and validate the recorded experimental results."""

    tables_dir = Path(tables_dir)

    data = {
        name: pd.read_csv(tables_dir / filename)
        for name, filename in INPUT_FILES.items()
    }

    with (tables_dir / "run_manifest.json").open(
        encoding="utf-8"
    ) as file:
        manifest = json.load(file)

    summary = data["summary"]
    trajectories = data["trajectories"]
    tradeoffs = data["tradeoffs"]
    validation = data["validation"]

    expected = {
        "summary": 40,
        "trajectories": 5160,
        "tradeoffs": 36,
        "validation": 24,
    }

    for name, count in expected.items():

        if len(data[name]) != count:
            raise ValueError(
                f"Unexpected row count for {name}"
            )

    if not summary["scenario_id"].is_unique:
        raise ValueError("Duplicate scenario IDs")

    if not summary["accepted"].astype(
        str
    ).str.lower().eq("true").all():

        raise ValueError(
            "Some experimental scenarios were not accepted"
        )

    if not tradeoffs["comparison_status"].eq(
        "comparable"
    ).all():

        raise ValueError(
            "Some comparisons are unavailable"
        )

    if not validation["validation_passed"].astype(
        str
    ).str.lower().eq("true").all():

        raise ValueError(
            "Original-problem validation failed"
        )

    if manifest["accepted_scenarios"] != 40:
        raise ValueError(
            "Run manifest reports incomplete experiments"
        )

    if manifest["objective_check_failures"] != 0:
        raise ValueError(
            "Objective comparison failures were recorded"
        )

    if (
        manifest["nested_checks_passed"]
        != manifest["nested_check_count"]
    ):
        raise ValueError(
            "Nested objective checks failed"
        )

    expected_ids = {
        item["scenario_id"]
        for item in manifest["catalog"]["scenarios"]
    }

    if set(summary["scenario_id"]) != expected_ids:
        raise ValueError(
            "Scenario catalog and results do not match"
        )

    if set(trajectories["scenario_id"]) != expected_ids:
        raise ValueError(
            "Trajectory scenario IDs do not match"
        )

    for scenario_id, group in trajectories.groupby(
        "scenario_id"
    ):

        group = group.sort_values("node_index")

        if not np.array_equal(
            group["node_index"].to_numpy(),
            np.arange(129),
        ):
            raise ValueError(
                f"Incomplete trajectory: {scenario_id}"
            )

        if not np.array_equal(
            group["time_days"].to_numpy(),
            np.arange(129),
        ):
            raise ValueError(
                f"Unexpected time grid: {scenario_id}"
            )

    numeric_fields = [
        "final_performance",
        "max_fatigue",
        "cumulative_load",
        "training_efficiency",
        "objective_value",
        "max_daily_load_change",
    ]

    if not np.isfinite(
        summary[numeric_fields].to_numpy(dtype=float)
    ).all():
        raise ValueError("Non-finite primary metrics")

    trajectory_fields = [
        "training_load_pct",
        "fitness",
        "fatigue",
        "performance",
    ]

    if not np.isfinite(
        trajectories[trajectory_fields].to_numpy(dtype=float)
    ).all():
        raise ValueError("Non-finite trajectory values")

    data["manifest"] = manifest

    return data


def get_scenario(summary, athlete, suffix):
    """Select a single scenario using its stable ID."""

    scenario_id = f"{athlete}_{suffix}"

    rows = summary.loc[
        summary["scenario_id"] == scenario_id
    ]

    if len(rows) != 1:
        raise ValueError(
            f"Expected one scenario: {scenario_id}"
        )

    return rows.iloc[0]


def get_trajectory(trajectories, athlete, suffix):
    """Return a trajectory ordered by its time nodes."""

    scenario_id = f"{athlete}_{suffix}"

    rows = trajectories.loc[
        trajectories["scenario_id"] == scenario_id
    ].sort_values("node_index")

    if len(rows) != 129:
        raise ValueError(
            f"Invalid trajectory: {scenario_id}"
        )

    return rows


def save_figure(fig, output_dir, name, dpi=300):
    """Save a figure as raster and scalable vector graphics."""

    output_dir = Path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    png = output_dir / f"{name}.png"
    svg = output_dir / f"{name}.svg"

    fig.savefig(
        png,
        dpi=dpi,
        bbox_inches="tight",
    )

    fig.savefig(
        svg,
        bbox_inches="tight",
    )

    plt.close(fig)

    return [png, svg]


def plot_trajectories(data, athlete, output_dir, dpi=300):
    """Compare training schedules and state trajectories."""

    fig, axes = plt.subplots(
        2, 2,
        figsize=(10, 8),
        layout="constrained",
    )

    fields = (
        ("training_load_pct", "Training load (%)"),
        ("fitness", "Fitness (a.u.)"),
        ("fatigue", "Fatigue (a.u.)"),
        ("performance", "Performance (a.u.)"),
    )

    # Original SLSQP and FBSM overlap numerically.
    # Plot FBSM only to avoid redundant curves.
    methods = (
        "traditional",
        "fbsm_original",
        "combined_moderate",
        "combined_strict",
    )

    for ax, (field, label) in zip(
        axes.flat, fields
    ):

        for method in methods:

            rows = get_trajectory(
                data["trajectories"],
                athlete,
                method,
            )

            style = {
                "color": COLORS[method],
                "label": METHOD_LABELS[method],
                "linewidth": 1.5,
                "linestyle": (
                    "--"
                    if method in (
                        "traditional",
                        "combined_strict",
                    )
                    else "-"
                ),
            }

            if field == "training_load_pct":

                ax.step(
                    rows["time_days"],
                    rows[field],
                    where="post",
                    **style,
                )

                ax.set_ylim(-3, 105)

            else:

                ax.plot(
                    rows["time_days"],
                    rows[field],
                    **style,
                )

        ax.set_xlabel("Time (days)")
        ax.set_ylabel(label)
        ax.set_title(label)
        ax.set_xlim(0, 128)

        if field == "fatigue":

            moderate = get_scenario(
                data["summary"],
                athlete,
                "combined_moderate",
            )

            ax.axhline(
                moderate["fatigue_limit_au"],
                color=COLORS["combined_moderate"],
                linestyle=":",
                linewidth=1.2,
                label="Moderate fatigue ceiling",
            )

    # One shared legend avoids covering the trajectories with enlarged text.
    handles, labels = axes[1, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=13)

    fig.suptitle(
        f"{ATHLETE_LABELS[athlete]}: training and state trajectories",
        fontsize=16,
        fontweight="bold",
    )

    return save_figure(
        fig,
        output_dir,
        f"{athlete}_trajectories",
        dpi,
    )


def plot_constraint_sensitivity(
    data, athlete, output_dir, dpi=300
):
    """Show retained performance and fatigue for each restriction."""

    reference = get_scenario(
        data["summary"],
        athlete,
        "slsqp_original",
    )

    groups = (
        (
            "Fatigue ceiling",
            [
                "slsqp_original",
                "fatigue_90",
                "fatigue_80",
                "fatigue_70",
                "fatigue_60",
            ],
            ["Original", "90%", "80%", "70%", "60%"],
        ),
        (
            "Prescribed recovery days",
            [
                "slsqp_original",
                "recovery_7d_20pct",
                "recovery_7d_10pct",
                "recovery_7d_0pct",
                "recovery_5d_20pct",
            ],
            [
                "Original",
                "7d / 20%",
                "7d / 10%",
                "7d / 0%",
                "5d / 20%",
            ],
        ),
        (
            "Daily load-change limit",
            [
                "slsqp_original",
                "daily_change_30",
                "daily_change_20",
                "daily_change_10",
            ],
            ["Original", "30 pp", "20 pp", "10 pp"],
        ),
    )

    fig, axes = plt.subplots(
        3, 1,
        figsize=(10, 10),
        layout="constrained",
    )

    for ax, (title, suffixes, labels) in zip(
        axes, groups
    ):

        rows = [
            get_scenario(
                data["summary"],
                athlete,
                suffix,
            )
            for suffix in suffixes
        ]

        performance = [
            100 * row["final_performance"]
            / reference["final_performance"]
            for row in rows
        ]

        fatigue = [
            100 * row["max_fatigue"]
            / reference["max_fatigue"]
            for row in rows
        ]

        x = np.arange(len(labels))
        width = 0.36

        ax.bar(
            x - width / 2,
            performance,
            width,
            color="#2563a6",
            label="Final performance retained",
        )

        ax.bar(
            x + width / 2,
            fatigue,
            width,
            color="#008577",
            label="Peak fatigue retained",
        )

        ax.axhline(
            100,
            color="#737373",
            linestyle=":",
            linewidth=1,
        )

        ax.set_xticks(x, labels)
        ax.set_ylabel("% of original optimum")
        ax.set_ylim(0, 110)
        ax.set_title(title)

    axes[0].legend(
        fontsize=13,
        loc="lower left",
    )

    fig.suptitle(
        f"{ATHLETE_LABELS[athlete]}: constraint sensitivity",
        fontsize=16,
        fontweight="bold",
    )

    return save_figure(
        fig,
        output_dir,
        f"{athlete}_constraint_sensitivity",
        dpi,
    )


def plot_tradeoffs(
    data, athlete, output_dir, dpi=300
):
    """Visualize observed performance-fatigue trade-offs."""

    summary = data["summary"]

    rows = summary.loc[
        (summary["athlete_id"] == athlete)
        & np.isclose(summary["A"], 0.0003)
        & (summary["method"] != "FBSM")
    ].copy()

    reference = get_scenario(
        summary,
        athlete,
        "slsqp_original",
    )

    rows["fatigue_retained"] = (
        100
        * rows["max_fatigue"]
        / reference["max_fatigue"]
    )

    rows["performance_retained"] = (
        100
        * rows["final_performance"]
        / reference["final_performance"]
    )

    styles = {
        "baseline": ("#737373", "s", "Baseline"),
        "fatigue_sensitivity": (
            "#2563a6", "o", "Fatigue only"
        ),
        "recovery_sensitivity": (
            "#9333a8", "^", "Recovery only"
        ),
        "daily_change_sensitivity": (
            "#b45309", "D", "Daily change only"
        ),
        "combined": (
            "#008577", "P", "Combined"
        ),
    }

    fig, ax = plt.subplots(
        figsize=(8, 6),
        layout="constrained",
    )

    for family, (color, marker, label) in styles.items():

        group = rows.loc[
            rows["family"] == family
        ]

        ax.scatter(
            group["fatigue_retained"],
            group["performance_retained"],
            color=color,
            marker=marker,
            s=65,
            label=label,
            alpha=0.9,
        )

    annotations = (
        ("slsqp_original", "Original", (-8, 10)),
        ("traditional", "Traditional", (-8, -14)),
        ("combined_moderate", "Moderate", (8, 8)),
        ("combined_strict", "Strict", (8, -14)),
    )

    for suffix, label, offset in annotations:

        row = get_scenario(
            rows,
            athlete,
            suffix,
        )

        ax.annotate(
            label,
            (
                row["fatigue_retained"],
                row["performance_retained"],
            ),
            xytext=offset,
            textcoords="offset points",
            fontsize=12,
            ha="right" if offset[0] < 0 else "left",
        )

    ax.set_xlabel(
        "Peak fatigue retained (% of original)"
    )

    ax.set_ylabel(
        "Final performance retained (% of original)"
    )

    ax.set_xlim(40, 107)
    ax.set_ylim(35, 107)

    ax.set_title(
        f"{ATHLETE_LABELS[athlete]}: observed trade-offs"
    )

    ax.legend(
        fontsize=12,
        loc="lower right",
    )

    return save_figure(
        fig,
        output_dir,
        f"{athlete}_performance_fatigue_tradeoff",
        dpi,
    )


def plot_penalty_sensitivity(
    data, athlete, output_dir, dpi=300
):
    """Compare matched original and constrained penalty cases."""

    penalties = [
        0.0001,
        0.0003,
        0.001,
    ]

    original_names = [
        "original_a0p0001",
        "slsqp_original",
        "original_a0p001",
    ]

    constrained_names = [
        "combined_a0p0001",
        "combined_moderate",
        "combined_a0p001",
    ]

    original = [
        get_scenario(
            data["summary"], athlete, name
        )
        for name in original_names
    ]

    constrained = [
        get_scenario(
            data["summary"], athlete, name
        )
        for name in constrained_names
    ]

    fields = (
        (
            "final_performance",
            "Final performance (a.u.)",
        ),
        (
            "cumulative_load",
            "Cumulative load (% day)",
        ),
        (
            "max_fatigue",
            "Maximum fatigue (a.u.)",
        ),
        (
            "training_efficiency",
            "Training efficiency",
        ),
    )

    fig, axes = plt.subplots(
        2, 2,
        figsize=(11, 7),
        layout="constrained",
    )

    for ax, (field, label) in zip(
        axes.flat, fields
    ):

        ax.plot(
            penalties,
            [row[field] for row in original],
            marker="o",
            color="#2563a6",
            label="Original SLSQP",
        )

        ax.plot(
            penalties,
            [row[field] for row in constrained],
            marker="s",
            color="#008577",
            label="Combined constraints",
        )

        ax.set_xscale("log")

        ax.set_xticks(
            penalties,
            ["0.0001", "0.0003", "0.001"],
        )

        ax.set_xlabel("Objective penalty A")
        ax.set_ylabel(label)
        ax.set_title(label)

    axes[0, 0].legend(fontsize=12)

    fig.suptitle(
        f"{ATHLETE_LABELS[athlete]}: penalty sensitivity",
        fontsize=16,
        fontweight="bold",
    )

    return save_figure(
        fig,
        output_dir,
        f"{athlete}_penalty_sensitivity",
        dpi,
    )


def plot_runtime_comparison(
    data, output_dir, dpi=300
):
    """Plot median runtimes from repeated validation trials."""

    medians = data["validation"].groupby(
        "scenario_id",
        sort=False,
    )[
        [
            "fbsm_runtime_seconds",
            "slsqp_runtime_seconds",
        ]
    ].median()

    y = np.arange(len(medians))

    fig, ax = plt.subplots(
        figsize=(10, 6),
        layout="constrained",
    )

    ax.barh(
        y - 0.18,
        medians["fbsm_runtime_seconds"],
        height=0.34,
        color="#2563a6",
        label="FBSM",
    )

    ax.barh(
        y + 0.18,
        medians["slsqp_runtime_seconds"],
        height=0.34,
        color="#008577",
        label="SLSQP",
    )

    ax.set_yticks(
        y,
        [
            name.replace("_", " ")
            for name in medians.index
        ],
    )

    ax.invert_yaxis()

    ax.set_xlabel(
        "Median wall-clock runtime (seconds)"
    )

    ax.set_title(
        "Original-problem solver runtime comparison"
    )

    ax.legend()

    return save_figure(
        fig,
        output_dir,
        "solver_runtime_comparison",
        dpi,
    )


def export_primary_table(data, path):
    """Export primary research results at full precision."""

    rows = []

    for athlete in ATHLETES:

        for method in PRIMARY_METHODS:

            row = get_scenario(
                data["summary"],
                athlete,
                method,
            ).to_dict()

            row["configuration"] = METHOD_LABELS[
                method
            ]

            rows.append(row)

    fields = [
        "scenario_id",
        "athlete_id",
        "configuration",
        "A",
        "final_performance",
        "final_fitness",
        "final_fatigue",
        "max_fatigue",
        "cumulative_load",
        "training_efficiency",
        "objective_value",
        "max_daily_load_change",
        "runtime_seconds",
        "iterations",
        "native_feasible",
        "max_bound_violation",
        "max_fatigue_violation",
        "max_recovery_violation",
        "max_daily_load_change_violation",
    ]

    table = pd.DataFrame(rows)[fields]

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    table.to_csv(path, index=False)

    return path


def generate_figures(data, output_dir, dpi=300):
    """Generate all nine research figures."""

    configure_style()

    paths = []

    for athlete in ATHLETES:

        paths.extend(
            plot_trajectories(
                data, athlete, output_dir, dpi
            )
        )

        paths.extend(
            plot_constraint_sensitivity(
                data, athlete, output_dir, dpi
            )
        )

        paths.extend(
            plot_tradeoffs(
                data, athlete, output_dir, dpi
            )
        )

        paths.extend(
            plot_penalty_sensitivity(
                data, athlete, output_dir, dpi
            )
        )

    paths.extend(
        plot_runtime_comparison(
            data, output_dir, dpi
        )
    )

    return paths


def main():
    """Generate figures and their reproducibility record."""

    data = load_results()

    paths = generate_figures(
        data,
        FIGURES_DIR,
        dpi=300,
    )

    primary_table = export_primary_table(
        data,
        TABLES_DIR / "primary_results.csv",
    )

    input_names = [
        *INPUT_FILES.values(),
        "run_manifest.json",
    ]

    manifest = {
        "experiment": "member_3_visualization",

        "matplotlib_version": matplotlib.__version__,
        "pandas_version": pd.__version__,

        "png_dpi": 300,

        "figure_count": len(paths) // 2,

        "generated_files": [
            path.name
            for path in paths
        ],

        "input_sha256": {
            filename: hashlib.sha256(
                (TABLES_DIR / filename).read_bytes()
            ).hexdigest()
            for filename in input_names
        },

        "figure_source_sha256": hashlib.sha256(
            Path(__file__).read_bytes()
        ).hexdigest(),

        "primary_table": primary_table.name,

        "optimization_rerun": False,

        "limitations": (
            "Figures describe simulated model outputs. "
            "No clinical validation is implied."
        ),
    }

    with (
        FIGURES_DIR / "figure_manifest.json"
    ).open("w", encoding="utf-8") as file:

        json.dump(
            manifest,
            file,
            indent=2,
            allow_nan=False,
        )

    print("=" * 68)
    print("MEMBER 3 - RESEARCH VISUALIZATION")
    print("=" * 68)

    for path in paths:
        print(f"Generated: {path.name}")

    print("-" * 68)
    print(f"Research figures: {len(paths) // 2}")
    print(f"Image files: {len(paths)}")
    print(f"Primary table: {primary_table}")
    print(f"Figure directory: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
