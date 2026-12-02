
"""Execute and export Member 3's comparative research experiments."""

import csv
import json
import hashlib
import platform

from copy import deepcopy
from pathlib import Path
from time import perf_counter
from datetime import datetime, timezone

import numpy as np
import scipy

from src.model import athlete_parameters, simulate
from src.baseline import traditional_training_load, solve_fbsm
from src.improvement import solve_improved

from src.evaluation import (
    summarize,
    compare,
    COMPARISON_METRICS,
    VIOLATION_METRICS,
)

from scripts.member_3_scenarios import (
    ATHLETES,
    build_catalog,
)

from scripts.member_3_validation import (
    TIME,
    INITIAL_STATE,
    SETTINGS,
    FBSM_OPTIONS,
    SLSQP_OPTIONS,
)


ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = (
    ROOT / "results" / "tables" / "member_3"
)

LOAD_TOLERANCE = 1e-6
FATIGUE_TOLERANCE = 1e-6
OBJECTIVE_TOLERANCE = 1e-5


def run_scenario(scenario):
    """Execute one experiment and retain its complete result."""

    parameters = athlete_parameters(
        scenario["athlete_id"]
    )

    objective = deepcopy(scenario["objective"])
    bounds = deepcopy(scenario["bounds"])
    constraints = deepcopy(scenario["constraints"])

    method = scenario["method"]

    metadata = {
        "scenario_id": scenario["scenario_id"],
        "athlete_id": scenario["athlete_id"],
        "method": method,
        "parameters": parameters,
        "initial_state": deepcopy(INITIAL_STATE),
        "objective": objective,
        "bounds": bounds,
        "constraints": constraints,
        "time_grid_days": TIME.tolist(),
        "numerical_settings": deepcopy(SETTINGS),
    }

    started = perf_counter()

    try:

        if method == "traditional":

            trajectory = simulate(
                TIME,
                traditional_training_load(TIME),
                parameters,
                INITIAL_STATE,
                SETTINGS,
            )

            metrics = summarize(
                trajectory,
                objective,
                bounds,
                SETTINGS,
                constraints,
            )

            result = {
                "trajectory": trajectory,
                "metrics": metrics,
                "objective_value": metrics["objective_value"],

                # A prescribed schedule is not an optimizer.
                "converged": None,

                "status": "evaluated_prescribed",
                "iterations": None,

                "diagnostics": {
                    "evaluation_status": "evaluated",
                    "trajectory_status": "complete",
                },

                "metadata": metadata,
            }

        elif method == "FBSM":

            if constraints:
                raise ValueError(
                    "Original FBSM does not enforce "
                    "the additional constraints"
                )

            result = solve_fbsm(
                TIME,
                parameters,
                INITIAL_STATE,
                objective,
                bounds,
                SETTINGS,
                FBSM_OPTIONS,
            )

            if result["trajectory"] is not None:

                result["metrics"] = summarize(
                    result["trajectory"],
                    objective,
                    bounds,
                    SETTINGS,
                )

                result["diagnostics"][
                    "evaluation_status"
                ] = "evaluated"

        elif method == "SLSQP":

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

        else:
            raise ValueError(
                f"Unknown method: {method}"
            )

    except Exception as exc:

        # Retain execution failures instead of silently
        # removing them from the experiment.
        result = {
            "trajectory": None,
            "metrics": None,
            "objective_value": None,
            "converged": False,
            "status": "execution_error",
            "iterations": None,

            "diagnostics": {
                "evaluation_status": "not_evaluated",
                "trajectory_status": "unavailable",
                "solver_message": (
                    f"{type(exc).__name__}: {exc}"
                ),
            },

            "metadata": metadata,
        }

    elapsed = perf_counter() - started

    result["metadata"].update(metadata)

    result["diagnostics"][
        "experiment_runtime_seconds"
    ] = elapsed

    return result


def native_feasible(result):
    """Return independent native feasibility or None."""

    metrics = result["metrics"]

    if metrics is None:
        return None

    for key in VIOLATION_METRICS:

        value = metrics[key]

        if value is None:
            continue

        tolerance = (
            FATIGUE_TOLERANCE
            if key == "max_fatigue_violation"
            else LOAD_TOLERANCE
        )

        if value > tolerance:
            return False

    return True


def result_accepted(result):
    """Determine whether a run is suitable for comparisons."""

    diagnostics = result["diagnostics"]

    complete = (
        diagnostics.get("trajectory_status")
        == "complete"
    )

    evaluated = (
        diagnostics.get("evaluation_status")
        == "evaluated"
    )

    method = result["metadata"]["method"]

    if method == "traditional":

        successful = (
            result["status"]
            == "evaluated_prescribed"
        )

    else:
        successful = result["converged"] is True

    metrics = result["metrics"]

    objective_consistent = (
        metrics is not None
        and result["objective_value"] is not None
        and abs(
            result["objective_value"]
            - metrics["objective_value"]
        ) <= OBJECTIVE_TOLERANCE
    )

    return bool(
        successful
        and complete
        and evaluated
        and objective_consistent
        and native_feasible(result) is True
    )


def summary_row(scenario, result):
    """Flatten one experiment into a CSV-compatible row."""

    metrics = result["metrics"] or {}

    constraints = scenario["constraints"]

    diagnostics = result["diagnostics"]

    row = {
        "scenario_id": scenario["scenario_id"],
        "athlete_id": scenario["athlete_id"],
        "method": scenario["method"],
        "family": scenario["family"],
        "primary": scenario["primary"],
        "reference_id": scenario["reference_id"],

        "A": scenario["objective"]["A"],

        "lower_bound_pct": scenario["bounds"]["lower"],
        "upper_bound_pct": scenario["bounds"]["upper"],

        "fatigue_limit_au": constraints.get(
            "max_fatigue"
        ),

        "recovery_max_load_pct": constraints.get(
            "recovery_max_load"
        ),

        "recovery_day_count": (
            len(constraints["recovery_days"])
            if "recovery_days" in constraints
            else None
        ),

        "recovery_days": json.dumps(
            constraints.get("recovery_days")
        ),

        "daily_change_limit_pp": constraints.get(
            "max_daily_load_change"
        ),

        "converged": result["converged"],
        "status": result["status"],
        "accepted": result_accepted(result),

        "native_feasible": native_feasible(result),

        "iterations": result["iterations"],

        "runtime_seconds": diagnostics.get(
            "experiment_runtime_seconds"
        ),

        "solver_runtime_seconds": diagnostics.get(
            "solver_runtime_seconds"
        ),

        "solver_message": diagnostics.get(
            "solver_message"
        ),

        "trajectory_status": diagnostics.get(
            "trajectory_status"
        ),

        "efficiency_status": metrics.get(
            "efficiency_status"
        ),
    }

    for key in (
        *COMPARISON_METRICS,
        *VIOLATION_METRICS,
    ):
        row[key] = metrics.get(key)

    return row


def trajectory_rows(scenario, result):
    """Export all available trajectory nodes."""

    trajectory = result["trajectory"]

    if trajectory is None:
        return []

    rows = []

    for index in range(len(trajectory["time"])):

        rows.append({
            "scenario_id": scenario["scenario_id"],
            "athlete_id": scenario["athlete_id"],
            "method": scenario["method"],

            "status": result["status"],
            "accepted": result_accepted(result),

            "node_index": index,

            "time_days": float(
                trajectory["time"][index]
            ),

            "training_load_pct": float(
                trajectory["training_load"][index]
            ),

            "fitness": float(
                trajectory["fitness"][index]
            ),

            "fatigue": float(
                trajectory["fatigue"][index]
            ),

            "performance": float(
                trajectory["performance"][index]
            ),

            # The final stored value is not an
            # additional effective training interval.
            "effective_interval": (
                index < len(trajectory["time"]) - 1
            ),
        })

    return rows


def violation_rows(scenario, result):
    """Export active, inactive and unavailable constraints."""

    metrics = result["metrics"] or {}
    constraints = scenario["constraints"]

    definitions = (
        (
            "training_bounds",
            "max_bound_violation",
            True,
            "percentage_points",
            LOAD_TOLERANCE,
            None,
        ),
        (
            "fatigue_ceiling",
            "max_fatigue_violation",
            "max_fatigue" in constraints,
            "arbitrary_units",
            FATIGUE_TOLERANCE,
            None,
        ),
        (
            "recovery_days",
            "max_recovery_violation",
            "recovery_days" in constraints,
            "percentage_points",
            LOAD_TOLERANCE,
            "recovery_days_violated",
        ),
        (
            "daily_load_change",
            "max_daily_load_change_violation",
            "max_daily_load_change" in constraints,
            "percentage_points",
            LOAD_TOLERANCE,
            "daily_load_change_days_violated",
        ),
    )

    rows = []

    for (
        name,
        metric_key,
        active,
        unit,
        tolerance,
        days_key,
    ) in definitions:

        violation = metrics.get(metric_key)

        if not active:
            status = "inactive"

        elif violation is None:
            status = "unavailable"

        elif violation <= tolerance:
            status = "satisfied"

        else:
            status = "violated"

        rows.append({
            "scenario_id": scenario["scenario_id"],
            "athlete_id": scenario["athlete_id"],

            "constraint": name,
            "active": active,
            "unit": unit,
            "tolerance": tolerance,

            "maximum_violation": violation,
            "constraint_status": status,

            # These day lists retain raw positive
            # violations, including numerical roundoff.
            "raw_violated_days": (
                json.dumps(metrics.get(days_key))
                if days_key is not None
                else None
            ),
        })

    return rows


def make_comparison_row(
    reference_scenario,
    candidate_scenario,
    results,
    kind,
):
    """Compare two explicitly matched experiments."""

    reference_id = reference_scenario["scenario_id"]
    candidate_id = candidate_scenario["scenario_id"]

    plan = {
        "kind": kind,

        "reference_constraints": (
            reference_scenario["constraints"]
        ),

        "candidate_constraints": (
            candidate_scenario["constraints"]
        ),

        "load_tolerance": LOAD_TOLERANCE,
        "fatigue_tolerance": FATIGUE_TOLERANCE,
        "objective_tolerance": OBJECTIVE_TOLERANCE,
    }

    comparison = compare(
        results[reference_id],
        results[candidate_id],
        plan,
    )

    row = {
        "reference_id": reference_id,
        "candidate_id": candidate_id,

        "athlete_id": candidate_scenario["athlete_id"],
        "family": candidate_scenario["family"],
        "A": candidate_scenario["objective"]["A"],

        "comparison_type": kind,

        "comparison_status": comparison[
            "comparison_status"
        ],

        "reference_status": comparison[
            "reference_status"
        ],

        "candidate_status": comparison[
            "candidate_status"
        ],

        "reason": comparison["reason"],

        "objective_check_passed": comparison[
            "objective_check_passed"
        ],
    }

    for key in COMPARISON_METRICS:

        row[f"reference_{key}"] = (
            comparison["reference_metrics"][key]
        )

        row[f"candidate_{key}"] = (
            comparison["candidate_metrics"][key]
        )

        row[f"delta_{key}"] = (
            comparison["absolute_changes"][key]
        )

        row[f"pct_change_{key}"] = (
            comparison["percentage_changes"][key]
        )

    for key in VIOLATION_METRICS:

        row[f"reference_under_candidate_{key}"] = (
            comparison[
                "reference_under_candidate_constraints"
            ][key]
        )

    return row


def build_comparison_rows(scenarios, results):
    """Build matched sensitivity and primary comparisons."""

    lookup = {
        scenario["scenario_id"]: scenario
        for scenario in scenarios
    }

    rows = []

    # Compare each constrained scenario with its
    # original SLSQP reference using identical A.
    for scenario in scenarios:

        reference_id = scenario["reference_id"]

        if reference_id is None:
            continue

        rows.append(
            make_comparison_row(
                lookup[reference_id],
                scenario,
                results,
                "constraint_change",
            )
        )

    # Add the primary traditional/FBSM/SLSQP comparisons.
    for athlete in ATHLETES:

        pairs = (
            (
                "traditional",
                "fbsm_original",
                "schedule_comparison",
            ),
            (
                "fbsm_original",
                "slsqp_original",
                "solver_only",
            ),
            (
                "fbsm_original",
                "combined_moderate",
                "constraint_change",
            ),
        )

        for reference, candidate, kind in pairs:

            rows.append(
                make_comparison_row(
                    lookup[f"{athlete}_{reference}"],
                    lookup[f"{athlete}_{candidate}"],
                    results,
                    kind,
                )
            )

    return rows


def check_nested_objectives(results):
    """Check objective monotonicity for nested feasible regions."""

    checks = []

    chains = (
        (
            "fatigue",
            (
                "slsqp_original",
                "fatigue_90",
                "fatigue_80",
                "fatigue_70",
                "fatigue_60",
            ),
        ),
        (
            "recovery_load",
            (
                "slsqp_original",
                "recovery_7d_20pct",
                "recovery_7d_10pct",
                "recovery_7d_0pct",
            ),
        ),
        (
            "daily_change",
            (
                "slsqp_original",
                "daily_change_30",
                "daily_change_20",
                "daily_change_10",
            ),
        ),
        (
            "combined",
            (
                "combined_moderate",
                "combined_strict",
            ),
        ),
    )

    for athlete in ATHLETES:

        for family, chain in chains:

            for looser, tighter in zip(
                chain[:-1], chain[1:]
            ):

                looser_id = f"{athlete}_{looser}"
                tighter_id = f"{athlete}_{tighter}"

                reference = results[looser_id]
                candidate = results[tighter_id]

                difference = None
                passed = False

                if (
                    result_accepted(reference)
                    and result_accepted(candidate)
                ):

                    difference = (
                        candidate["objective_value"]
                        - reference["objective_value"]
                    )

                    passed = (
                        difference
                        <= OBJECTIVE_TOLERANCE
                    )

                checks.append({
                    "athlete_id": athlete,
                    "family": family,

                    "looser_scenario": looser_id,
                    "tighter_scenario": tighter_id,

                    "objective_change": difference,

                    "tolerance": OBJECTIVE_TOLERANCE,

                    "passed": bool(passed),
                })

    return checks


def write_csv(path, rows):
    """Write a list of dictionaries without losing precision."""

    if not rows:
        raise ValueError(
            f"No rows available for {path.name}"
        )

    with path.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0]),
        )

        writer.writeheader()
        writer.writerows(rows)


def code_fingerprints():
    """Record the exact implementation used for the experiment."""

    paths = (
        "src/model.py",
        "src/baseline.py",
        "src/improvement.py",
        "src/evaluation.py",
        "scripts/member_3_scenarios.py",
        "scripts/member_3_validation.py",
        "scripts/member_3_analysis.py",
    )

    return {
        path: hashlib.sha256(
            (ROOT / path).read_bytes()
        ).hexdigest()
        for path in paths
    }


def main():
    """Run the complete catalog and export research evidence."""

    catalog = build_catalog()

    scenarios = catalog["scenarios"]

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("=" * 76)
    print("MEMBER 3 - COMPARATIVE EXPERIMENTAL ANALYSIS")
    print("=" * 76)

    results = {}
    summaries = []
    trajectories = []
    violations = []

    for index, scenario in enumerate(
        scenarios, start=1
    ):

        scenario_id = scenario["scenario_id"]

        result = run_scenario(scenario)

        results[scenario_id] = result

        row = summary_row(
            scenario,
            result,
        )

        summaries.append(row)

        trajectories.extend(
            trajectory_rows(scenario, result)
        )

        violations.extend(
            violation_rows(scenario, result)
        )

        performance = row["final_performance"]

        performance_text = (
            f"{performance:.4f}"
            if performance is not None
            else "N/A"
        )

        status = (
            "PASS"
            if row["accepted"]
            else "FAIL"
        )

        print(
            f"[{index:02d}/{len(scenarios)}] "
            f"{scenario_id:<40} "
            f"{status:<5} "
            f"Performance={performance_text}"
        )

    comparisons = build_comparison_rows(
        scenarios,
        results,
    )

    nested_checks = check_nested_objectives(
        results
    )

    tables = {
        "comparison_summary.csv": summaries,
        "comparison_trajectories.csv": trajectories,
        "constraint_tradeoffs.csv": comparisons,
        "constraint_violations.csv": violations,
        "nested_objective_checks.csv": nested_checks,
    }

    for filename, rows in tables.items():

        # Preserve a header-only trajectory export
        # if no run produced a usable trajectory.
        if (
            filename == "comparison_trajectories.csv"
            and not rows
        ):
            fields = [
                "scenario_id", "athlete_id", "method",
                "status", "accepted", "node_index",
                "time_days", "training_load_pct",
                "fitness", "fatigue", "performance",
                "effective_interval",
            ]

            with (OUTPUT_DIR / filename).open(
                "w", newline="", encoding="utf-8"
            ) as file:

                csv.DictWriter(
                    file, fieldnames=fields
                ).writeheader()

            continue

        write_csv(
            OUTPUT_DIR / filename,
            rows,
        )

    accepted_count = sum(
        row["accepted"]
        for row in summaries
    )

    comparable_count = sum(
        row["comparison_status"] == "comparable"
        for row in comparisons
    )

    objective_failures = sum(
        row["objective_check_passed"] is False
        for row in comparisons
    )

    nested_passed = sum(
        row["passed"]
        for row in nested_checks
    )

    manifest = {
        "experiment": "member_3_comparative_analysis",

        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "design_status": "exploratory",

        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },

        "platform": platform.platform(),

        "catalog": catalog,

        "tolerances": {
            "load": LOAD_TOLERANCE,
            "fatigue": FATIGUE_TOLERANCE,
            "objective": OBJECTIVE_TOLERANCE,
        },

        "timing_definition": (
            "One wall-clock measurement per scenario, "
            "covering its complete solve or prescribed "
            "simulation and native evaluation. "
            "Excludes comparison and CSV output. "
            "Not a repeated runtime benchmark."
        ),

        "code_sha256": code_fingerprints(),

        "scenario_count": len(scenarios),
        "accepted_scenarios": accepted_count,

        "failed_scenarios": [
            row["scenario_id"]
            for row in summaries
            if not row["accepted"]
        ],

        "comparison_count": len(comparisons),
        "comparable_count": comparable_count,

        "objective_check_failures": objective_failures,

        "nested_check_count": len(nested_checks),
        "nested_checks_passed": nested_passed,

        "output_row_counts": {
            filename: len(rows)
            for filename, rows in tables.items()
        },

        "limitations": (
            "Simulation-only evidence. Constraint "
            "thresholds are experimental assumptions, "
            "not clinical safety limits."
        ),
    }

    with (OUTPUT_DIR / "run_manifest.json").open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            manifest,
            file,
            indent=2,
            allow_nan=False,
        )

    print("=" * 76)

    print(
        f"Accepted scenarios: "
        f"{accepted_count}/{len(scenarios)}"
    )

    print(
        f"Comparable results: "
        f"{comparable_count}/{len(comparisons)}"
    )

    print(
        f"Objective comparison failures: "
        f"{objective_failures}"
    )

    print(
        f"Nested objective checks: "
        f"{nested_passed}/{len(nested_checks)}"
    )

    print(f"Trajectory rows: {len(trajectories)}")

    print(f"Results directory: {OUTPUT_DIR}")

    if (
        accepted_count != len(scenarios)
        or comparable_count != len(comparisons)
        or objective_failures != 0
        or nested_passed != len(nested_checks)
    ):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
