
"""Validate SLSQP against FBSM and the discrete analytical optimum."""

import csv
import json
import platform

from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np
import scipy

from src.model import athlete_parameters, simulate
from src.baseline import solve_fbsm
from src.improvement import solve_improved
from src.evaluation import summarize


ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = ROOT / "results" / "tables" / "member_3"

TIME = np.arange(129, dtype=float)

INITIAL_STATE = {
    "fitness": 0.0,
    "fatigue": 0.0,
    "performance_offset": 0.0,
}

SETTINGS = {
    "method": "exact",
    "control": "left",
    "time_unit": "day",
    "load_unit": "percent",
    "state_unit": "arbitrary",
}

OBJECTIVE_DEFINITION = (
    "terminal_fitness_minus_fatigue_minus_squared_load_integral"
)

FBSM_OPTIONS = {
    "initial_control": 50.0,
    "relaxation": 0.5,
    "tolerance": 1e-6,
    "max_iterations": 500,
}

SLSQP_OPTIONS = {
    "initial_control": 50.0,
    "max_iterations": 1000,
    "ftol": 1e-11,
    "load_tolerance": 1e-6,
    "fatigue_tolerance": 1e-6,
}

VALIDATION_TOLERANCES = {
    "fbsm_control_atol": 1e-6,
    "slsqp_control_atol": 0.05,
    "objective_atol": 1e-5,
    "performance_atol": 0.1,
    "bound_atol": 1e-6,
}

SCENARIOS = (
    ("athlete_1_lb0", "athlete_1", 0.0003, 0.0),
    ("athlete_1_lb20", "athlete_1", 0.0003, 20.0),
    ("athlete_1_lb40", "athlete_1", 0.0003, 40.0),

    ("athlete_2_lb0", "athlete_2", 0.0003, 0.0),
    ("athlete_2_lb20", "athlete_2", 0.0003, 20.0),
    ("athlete_2_lb40", "athlete_2", 0.0003, 40.0),

    ("athlete_1_a0p0001", "athlete_1", 0.0001, 0.0),
    ("athlete_1_a0p001", "athlete_1", 0.001, 0.0),
)


def analytical_reference(time, parameters, objective, bounds):
    """Calculate the original exact discrete box-constrained optimum."""

    time = np.asarray(time, dtype=float)

    h = np.diff(time)
    remaining_time = time[-1] - time[1:]

    tau1 = parameters["tau1"]
    tau2 = parameters["tau2"]
    k1 = parameters["k1"]
    k2 = parameters["k2"]

    fitness_coefficient = (
        k1
        * tau1
        * -np.expm1(-h / tau1)
        * np.exp(-remaining_time / tau1)
    )

    fatigue_coefficient = (
        k2
        * tau2
        * -np.expm1(-h / tau2)
        * np.exp(-remaining_time / tau2)
    )

    load = np.clip(
        (fitness_coefficient - fatigue_coefficient)
        / (2.0 * objective["A"] * h),
        bounds["lower"],
        bounds["upper"],
    )

    trajectory = simulate(
        time,
        np.r_[load, load[-1]],
        parameters,
        INITIAL_STATE,
        SETTINGS,
    )

    metrics = summarize(
        trajectory,
        objective,
        bounds,
        SETTINGS,
    )

    return trajectory, metrics


def _run_fbsm(parameters, objective, bounds):
    """Time the complete FBSM solve and evaluation."""

    started = perf_counter()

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

        result["diagnostics"]["evaluation_status"] = (
            "evaluated"
        )

    elapsed = perf_counter() - started

    return result, elapsed


def _run_slsqp(parameters, objective, bounds):
    """Time the complete SLSQP solve and evaluation."""

    started = perf_counter()

    result = solve_improved(
        TIME,
        parameters,
        INITIAL_STATE,
        objective,
        bounds,
        {},
        SETTINGS,
        SLSQP_OPTIONS,
    )

    elapsed = perf_counter() - started

    return result, elapsed


def _evaluate_agreement(result, reference, reference_metrics):
    """Measure agreement with the independent analytical optimum."""

    if (
        result["trajectory"] is None
        or result["metrics"] is None
    ):
        return {
            "control_error": None,
            "objective_error": None,
            "performance_error": None,
            "bound_violation": None,
            "native_objective_error": None,
        }

    actual_load = (
        result["trajectory"]["training_load"][:-1]
    )

    reference_load = reference["training_load"][:-1]

    metrics = result["metrics"]

    return {
        "control_error": float(
            np.max(
                np.abs(actual_load - reference_load)
            )
        ),

        "objective_error": abs(
            metrics["objective_value"]
            - reference_metrics["objective_value"]
        ),

        "performance_error": abs(
            metrics["final_performance"]
            - reference_metrics["final_performance"]
        ),

        "bound_violation": (
            metrics["max_bound_violation"]
        ),

        "native_objective_error": abs(
            result["objective_value"]
            - metrics["objective_value"]
        ),
    }


def _passes_validation(result, errors, control_tolerance):
    """Check predefined numerical acceptance conditions."""

    if not result["converged"]:
        return False

    if any(value is None for value in errors.values()):
        return False

    tolerance = VALIDATION_TOLERANCES

    return bool(
        errors["control_error"] <= control_tolerance

        and errors["objective_error"]
        <= tolerance["objective_atol"]

        and errors["performance_error"]
        <= tolerance["performance_atol"]

        and errors["bound_violation"]
        <= tolerance["bound_atol"]

        and errors["native_objective_error"]
        <= tolerance["objective_atol"]
    )


def validate_box_case(scenario, repetition=1):
    """Compare both solvers on one identical original problem."""

    scenario_id, athlete_id, penalty, lower = scenario

    parameters = athlete_parameters(athlete_id)

    objective = {
        "A": penalty,
        "definition": OBJECTIVE_DEFINITION,
    }

    bounds = {
        "lower": lower,
        "upper": 100.0,
    }

    reference, reference_metrics = analytical_reference(
        TIME,
        parameters,
        objective,
        bounds,
    )

    # Alternate execution order to reduce systematic
    # timing bias between the two methods.
    if repetition % 2 == 1:

        fbsm, fbsm_time = _run_fbsm(
            parameters, objective, bounds
        )

        slsqp, slsqp_time = _run_slsqp(
            parameters, objective, bounds
        )

    else:

        slsqp, slsqp_time = _run_slsqp(
            parameters, objective, bounds
        )

        fbsm, fbsm_time = _run_fbsm(
            parameters, objective, bounds
        )

    row = {
        "scenario_id": scenario_id,
        "athlete_id": athlete_id,
        "A": penalty,
        "lower_bound_pct": lower,
        "upper_bound_pct": 100.0,
        "repetition": repetition,

        "analytical_objective": (
            reference_metrics["objective_value"]
        ),

        "analytical_performance": (
            reference_metrics["final_performance"]
        ),
    }

    for name, result, elapsed in (
        ("fbsm", fbsm, fbsm_time),
        ("slsqp", slsqp, slsqp_time),
    ):

        errors = _evaluate_agreement(
            result,
            reference,
            reference_metrics,
        )

        passed = _passes_validation(
            result,
            errors,
            VALIDATION_TOLERANCES[
                f"{name}_control_atol"
            ],
        )

        row[f"{name}_converged"] = result["converged"]
        row[f"{name}_status"] = result["status"]
        row[f"{name}_iterations"] = result["iterations"]
        row[f"{name}_runtime_seconds"] = elapsed
        row[f"{name}_objective"] = result["objective_value"]

        row[f"{name}_performance"] = (
            result["metrics"]["final_performance"]
            if result["metrics"] is not None
            else None
        )

        for key, value in errors.items():
            row[f"{name}_{key}"] = value

        row[f"{name}_passed"] = passed

    row["validation_passed"] = bool(
        row["fbsm_passed"] and row["slsqp_passed"]
    )

    return row


def main():
    """Execute and export the complete validation experiment."""

    repetitions = 3

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("MEMBER 3 - ORIGINAL PROBLEM VALIDATION")
    print("=" * 76)

    # Untimed warm-up pair, excluded from reported results.
    validate_box_case(SCENARIOS[0])

    rows = []

    for scenario in SCENARIOS:

        scenario_rows = []

        for repetition in range(1, repetitions + 1):

            row = validate_box_case(
                scenario,
                repetition=repetition,
            )

            rows.append(row)
            scenario_rows.append(row)

        passed = all(
            row["validation_passed"]
            for row in scenario_rows
        )

        status = "PASS" if passed else "FAIL"

        fbsm_median = median(
            row["fbsm_runtime_seconds"]
            for row in scenario_rows
        )

        slsqp_median = median(
            row["slsqp_runtime_seconds"]
            for row in scenario_rows
        )

        errors = [
            row["slsqp_control_error"]
            for row in scenario_rows
            if row["slsqp_control_error"] is not None
        ]

        maximum_error = (
            f"{max(errors):.8f}"
            if errors
            else "N/A"
        )

        print(
            f"{scenario[0]:<23} "
            f"{status:<5} "
            f"FBSM={fbsm_median:.5f}s  "
            f"SLSQP={slsqp_median:.5f}s  "
            f"error={maximum_error}"
        )

    # Preserve all trials, including unsuccessful ones.
    csv_path = OUTPUT_DIR / "solver_validation.csv"

    with csv_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0]),
        )

        writer.writeheader()
        writer.writerows(rows)

    manifest = {
        "experiment": "original_box_problem_validation",

        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },

        "platform": platform.platform(),

        "time_grid": TIME.tolist(),

        "initial_state": INITIAL_STATE,

        "numerical_settings": SETTINGS,

        "fbsm_options": FBSM_OPTIONS,

        "slsqp_options": SLSQP_OPTIONS,

        "validation_tolerances": VALIDATION_TOLERANCES,

        "scenario_count": len(SCENARIOS),

        "scenarios": SCENARIOS,

        "repetitions": repetitions,

        "warmup_pairs_excluded": 1,

        "timing_definition": (
            "Wall-clock time for complete solver API "
            "and evaluation; excludes analytical "
            "reference, warm-up and file output."
        ),

        "additional_constraints": {},

        "passed_trials": sum(
            row["validation_passed"]
            for row in rows
        ),

        "total_trials": len(rows),
    }

    manifest_path = (
        OUTPUT_DIR / "solver_validation_manifest.json"
    )

    with manifest_path.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            manifest,
            file,
            indent=2,
        )

    passed_count = manifest["passed_trials"]

    print("=" * 76)

    print(
        f"Passed validation trials: "
        f"{passed_count}/{len(rows)}"
    )

    print(f"Results: {csv_path}")
    print(f"Manifest: {manifest_path}")

    if passed_count != len(rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
