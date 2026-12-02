
"""Member 3: consistent baseline and improvement evaluation."""

import numpy as np


def load_integrals(time, training_load, control):
    """Return exact unsquared and squared training load integrals.

    Training loads are expressed in percentage points (0-100).

    Supported control representations:
        left: Left-held interval control.
        right: Right-held interval control.
        linear: Linear interpolation between consecutive nodes.
    """

    if control not in ("left", "right", "linear"):
        raise ValueError("control must be left, right or linear")

    arrays = []

    for name, values in (
        ("time", time),
        ("training_load", training_load),
    ):
        raw = np.asarray(values)

        if raw.ndim != 1 or raw.dtype.kind not in "iuf":
            raise ValueError(
                f"{name} must be a one-dimensional real numeric array"
            )

        array = raw.astype(float)

        if not np.all(np.isfinite(array)):
            raise ValueError(
                f"{name} must contain only finite values"
            )

        arrays.append(array)

    t, w = arrays

    if t.size < 2 or w.shape != t.shape:
        raise ValueError(
            "time and training_load must have the same length >= 2"
        )

    if np.any((w < 0) | (w > 100)):
        raise ValueError(
            "training_load must be in [0, 100] percentage points"
        )

    with np.errstate(over="ignore", invalid="ignore"):
        h = np.diff(t)

        if not np.all(np.isfinite(h)) or np.any(h <= 0):
            raise ValueError(
                "time must have finite, strictly positive interval widths"
            )

        if control == "linear":
            left = w[:-1]
            right = w[1:]

            cumulative = np.sum(
                h * (left + right) / 2
            )

            squared = np.sum(
                h * (left**2 + left * right + right**2) / 3
            )

        else:
            q = w[:-1] if control == "left" else w[1:]

            cumulative = np.sum(h * q)
            squared = np.sum(h * q**2)

    if not np.isfinite(cumulative) or not np.isfinite(squared):
        raise ValueError(
            "load integrals exceed the finite numeric range"
        )

    return float(cumulative), float(squared)

_OBJECTIVE_DEFINITION = (
    "terminal_fitness_minus_fatigue_minus_squared_load_integral"
)


def _real_scalar(value, name):
    """Validate and return a finite real scalar."""

    array = np.asarray(value)

    if (
        array.ndim != 0
        or array.dtype.kind not in "iuf"
        or not np.isfinite(array)
    ):
        raise ValueError(f"{name} must be a finite real scalar")

    return float(array)


def _real_vector(value, name):
    """Validate and return a finite real vector."""

    array = np.asarray(value)

    if (
        array.ndim != 1
        or array.dtype.kind not in "iuf"
        or not np.all(np.isfinite(array))
    ):
        raise ValueError(
            f"{name} must be a finite real one-dimensional array"
        )

    return array.astype(float, copy=True)




def _validate_recovery_constraints(
    constraints,
    time,
    control,
    lower,
):
    """Validate prescribed recovery days and their load limit.

    Recovery days use one-based interval numbering.
    Day 1 corresponds to the first effective interval.
    """

    has_days = "recovery_days" in constraints
    has_limit = "recovery_max_load" in constraints

    if not has_days and not has_limit:
        return None, None

    if has_days != has_limit:
        raise ValueError(
            "recovery_days and recovery_max_load "
            "must be provided together"
        )

    if control not in ("left", "right"):
        raise ValueError(
            "Recovery constraints require held controls"
        )

    if not np.all(np.diff(time) == 1.0):
        raise ValueError(
            "Recovery constraints require a daily time grid"
        )

    days = constraints["recovery_days"]

    if not isinstance(days, (list, tuple)):
        raise ValueError(
            "recovery_days must be a list or tuple"
        )

    if not days:
        raise ValueError(
            "recovery_days must not be empty"
        )

    validated_days = []
    number_of_days = len(time) - 1

    for day in days:

        if isinstance(day, (bool, np.bool_)) or not isinstance(
            day, (int, np.integer)
        ):
            raise ValueError(
                "Recovery days must be integers"
            )

        if not 1 <= day <= number_of_days:
            raise ValueError(
                f"Recovery day must be between "
                f"1 and {number_of_days}"
            )

        validated_days.append(int(day))

    if len(set(validated_days)) != len(validated_days):
        raise ValueError(
            "Duplicate recovery days are not allowed"
        )

    recovery_limit = _real_scalar(
        constraints["recovery_max_load"],
        "constraints.recovery_max_load",
    )

    if not 0 <= recovery_limit <= 100:
        raise ValueError(
            "Recovery load limit must be in [0, 100]"
        )

    if recovery_limit < lower:
        raise ValueError(
            "Recovery load limit conflicts with "
            "the minimum training load"
        )

    return sorted(validated_days), recovery_limit



def summarize(
    trajectory,
    objective,
    bounds,
    numerical_settings,
    constraints=None,
):
    """Calculate common training-program evaluation metrics.

    Uses the shared simulator and exact load integrals.

    Supports optional constraints:
        - Maximum accumulated fatigue.
        - Prescribed recovery-day loads.
        - Maximum daily training load changes.

    Does not modify the supplied trajectory.
    """

    # Validate additional constraints.
    if constraints is None:
        constraints = {}

    if not isinstance(constraints, dict):
        raise ValueError(
            "constraints must be a dictionary or None"
        )

    supported_constraints = {
        "max_fatigue",
        "recovery_days",
        "recovery_max_load",
        "max_daily_load_change",
    }

    unknown_constraints = (
        set(constraints) - supported_constraints
    )

    if unknown_constraints:
        raise ValueError(
            f"Unsupported constraints: {unknown_constraints}"
        )

    # Validate maximum fatigue.
    fatigue_limit = None

    if "max_fatigue" in constraints:
        fatigue_limit = _real_scalar(
            constraints["max_fatigue"],
            "constraints.max_fatigue",
        )

        if fatigue_limit < 0:
            raise ValueError(
                "Maximum fatigue must be non-negative"
            )

    # Validate maximum daily load change.
    daily_change_limit = None

    if "max_daily_load_change" in constraints:
        daily_change_limit = _real_scalar(
            constraints["max_daily_load_change"],
            "constraints.max_daily_load_change",
        )

        if not 0 <= daily_change_limit <= 100:
            raise ValueError(
                "Maximum daily load change "
                "must be in [0, 100]"
            )

    # Validate trajectory structure.
    required_fields = {
        "time",
        "training_load",
        "fitness",
        "fatigue",
        "performance",
        "metadata",
    }

    if (
        not isinstance(trajectory, dict)
        or not required_fields.issubset(trajectory)
    ):
        raise ValueError(
            "trajectory is missing required fields"
        )

    # Validate objective.
    if (
        not isinstance(objective, dict)
        or set(objective) != {"A", "definition"}
    ):
        raise ValueError(
            "objective must contain exactly A and definition"
        )

    A = _real_scalar(objective["A"], "objective.A")

    if A <= 0:
        raise ValueError("objective.A must be positive")

    if objective["definition"] != _OBJECTIVE_DEFINITION:
        raise ValueError("Unsupported objective definition")

    # Validate original training load bounds.
    if (
        not isinstance(bounds, dict)
        or set(bounds) != {"lower", "upper"}
    ):
        raise ValueError(
            "bounds must contain exactly lower and upper"
        )

    lower = _real_scalar(bounds["lower"], "bounds.lower")
    upper = _real_scalar(bounds["upper"], "bounds.upper")

    if not 0 <= lower <= upper <= 100:
        raise ValueError(
            "bounds must satisfy 0 <= lower <= upper <= 100"
        )

    # Validate numerical settings.
    required_settings = {
        "method",
        "control",
        "time_unit",
        "load_unit",
        "state_unit",
    }

    if (
        not isinstance(numerical_settings, dict)
        or set(numerical_settings) != required_settings
    ):
        raise ValueError("Invalid numerical settings")

    expected_settings = {
        "method": "exact",
        "time_unit": "day",
        "load_unit": "percent",
        "state_unit": "arbitrary",
    }

    for key, expected in expected_settings.items():
        if numerical_settings[key] != expected:
            raise ValueError(f"{key} must be {expected}")

    metadata = trajectory["metadata"]

    if (
        not isinstance(metadata, dict)
        or metadata.get("numerical_settings")
        != numerical_settings
    ):
        raise ValueError(
            "Evaluation settings must match trajectory settings"
        )

    control = numerical_settings["control"]

    # Extract trajectory arrays.
    time = _real_vector(
        trajectory["time"], "time"
    )

    load = _real_vector(
        trajectory["training_load"], "training_load"
    )

    fitness = _real_vector(
        trajectory["fitness"], "fitness"
    )

    fatigue = _real_vector(
        trajectory["fatigue"], "fatigue"
    )

    performance = _real_vector(
        trajectory["performance"], "performance"
    )

    for array in (load, fitness, fatigue, performance):
        if array.shape != time.shape:
            raise ValueError(
                "All trajectory arrays must have equal lengths"
            )

    # Exact training load integrals.
    cumulative_load, squared_load = load_integrals(
        time,
        load,
        control,
    )

    # Terminal and peak states.
    final_performance = float(performance[-1])
    final_fitness = float(fitness[-1])
    final_fatigue = float(fatigue[-1])
    maximum_fatigue = float(np.max(fatigue))

    # Independently evaluate the fatigue ceiling.
    fatigue_violation = None

    if fatigue_limit is not None:

        if control not in ("left", "right"):
            raise ValueError(
                "Continuous fatigue ceiling evaluation requires "
                "left-held or right-held controls"
            )

        fatigue_violation = float(
            max(0.0, maximum_fatigue - fatigue_limit)
        )

    # Training efficiency.
    if cumulative_load == 0:
        efficiency = None
        efficiency_status = "undefined_zero_load"
    else:
        efficiency = final_performance / cumulative_load
        efficiency_status = "defined"

    # Original objective function.
    objective_value = (
        final_fitness
        - final_fatigue
        - A * squared_load
    )

    # Select effective controls.
    if control == "left":
        effective_load = load[:-1]
    elif control == "right":
        effective_load = load[1:]
    else:
        effective_load = load

    # Evaluate original training load bounds.
    lower_violation = float(
        np.max(np.maximum(lower - effective_load, 0.0))
    )

    upper_violation = float(
        np.max(np.maximum(effective_load - upper, 0.0))
    )

    max_bound_violation = max(
        lower_violation,
        upper_violation,
    )

    # Validate prescribed recovery constraints.
    recovery_days, recovery_limit = (
        _validate_recovery_constraints(
            constraints,
            time,
            control,
            lower,
        )
    )

    recovery_violation = None
    recovery_days_violated = None
    recovery_day_count = None

    # Independently evaluate recovery-day violations.
    if recovery_days is not None:

        recovery_indices = (
            np.asarray(recovery_days, dtype=int) - 1
        )

        recovery_loads = effective_load[recovery_indices]

        recovery_violations = np.maximum(
            recovery_loads - recovery_limit,
            0.0,
        )

        recovery_violation = float(
            np.max(recovery_violations)
        )

        recovery_days_violated = [
            day
            for day, violation in zip(
                recovery_days,
                recovery_violations,
            )
            if violation > 0.0
        ]

        recovery_day_count = len(recovery_days)

    # Determine whether daily load changes are defined.
    intervals = np.diff(time)

    daily_held_controls = (
        control in ("left", "right")
        and np.all(intervals == 1.0)
    )

    max_daily_change = None
    daily_changes = None

    if daily_held_controls:

        daily_changes = np.abs(
            np.diff(effective_load)
        )

        if daily_changes.size > 0:
            max_daily_change = float(
                np.max(daily_changes)
            )
        else:
            max_daily_change = 0.0

    # Independently evaluate daily load-change constraints.
    daily_change_violation = None
    daily_change_days_violated = None

    if daily_change_limit is not None:

        if not daily_held_controls:
            raise ValueError(
                "Daily load-change constraints require "
                "held controls on a daily time grid"
            )

        daily_change_violations = np.maximum(
            daily_changes - daily_change_limit,
            0.0,
        )

        if daily_change_violations.size > 0:
            daily_change_violation = float(
                np.max(daily_change_violations)
            )
        else:
            daily_change_violation = 0.0

        # Each violation is associated with the destination day.
        daily_change_days_violated = [
            int(index + 2)
            for index in np.flatnonzero(
                daily_change_violations > 0.0
            )
        ]

    # Reject numerical overflow.
    if not np.isfinite(objective_value):
        raise ValueError("Non-finite objective value")

    if efficiency is not None and not np.isfinite(efficiency):
        raise ValueError("Non-finite training efficiency")

    return {
        "final_performance": final_performance,
        "final_fitness": final_fitness,
        "final_fatigue": final_fatigue,
        "max_fatigue": maximum_fatigue,

        "fatigue_limit": fatigue_limit,
        "max_fatigue_violation": fatigue_violation,

        "fatigue_peak_definition": (
            "continuous_peak"
            if control in ("left", "right")
            else "sampled_node_peak"
        ),

        "cumulative_load": cumulative_load,
        "squared_load_integral": squared_load,

        "training_efficiency": efficiency,
        "efficiency_status": efficiency_status,

        "objective_value": float(objective_value),

        "max_daily_load_change": max_daily_change,

        "daily_load_change_limit": daily_change_limit,
        "max_daily_load_change_violation": (
            daily_change_violation
        ),
        "daily_load_change_days_violated": (
            daily_change_days_violated
        ),

        "lower_bound_violation": lower_violation,
        "upper_bound_violation": upper_violation,
        "max_bound_violation": max_bound_violation,

        "recovery_days": recovery_days,
        "recovery_max_load": recovery_limit,
        "recovery_day_count": recovery_day_count,
        "max_recovery_violation": recovery_violation,
        "recovery_days_violated": recovery_days_violated,
    }

COMPARISON_METRICS = (
    "final_performance",
    "final_fitness",
    "final_fatigue",
    "max_fatigue",
    "cumulative_load",
    "squared_load_integral",
    "training_efficiency",
    "objective_value",
    "max_daily_load_change",
)

VIOLATION_METRICS = (
    "max_bound_violation",
    "max_fatigue_violation",
    "max_recovery_violation",
    "max_daily_load_change_violation",
)


def compare(
    baseline_result,
    improved_result,
    comparison_plan,
):
    """Compare two evaluated, mathematically matched results.

    Supported comparison types:
        solver_only:
            Identical mathematical optimization problems.

        constraint_change:
            Original problem versus additional constraints.

        schedule_comparison:
            Comparison involving a prescribed schedule or
            a different optimization formulation.

    Differences are calculated as candidate minus reference.

    Percentage differences are reported only when the
    reference metric is strictly positive.
    """

    required_plan = {
        "kind",
        "reference_constraints",
        "candidate_constraints",
        "load_tolerance",
        "fatigue_tolerance",
        "objective_tolerance",
    }

    if (
        not isinstance(comparison_plan, dict)
        or set(comparison_plan) != required_plan
    ):
        raise ValueError("Invalid comparison plan")

    kind = comparison_plan["kind"]

    if kind not in (
        "solver_only",
        "constraint_change",
        "schedule_comparison",
    ):
        raise ValueError("Unsupported comparison type")

    tolerances = {}

    for key in (
        "load_tolerance",
        "fatigue_tolerance",
        "objective_tolerance",
    ):
        value = _real_scalar(
            comparison_plan[key], key
        )

        if value <= 0:
            raise ValueError(
                f"{key} must be positive"
            )

        tolerances[key] = value

    reference_constraints = (
        comparison_plan["reference_constraints"]
    )

    candidate_constraints = (
        comparison_plan["candidate_constraints"]
    )

    if not isinstance(reference_constraints, dict):
        raise ValueError(
            "reference_constraints must be a dictionary"
        )

    if not isinstance(candidate_constraints, dict):
        raise ValueError(
            "candidate_constraints must be a dictionary"
        )

    if (
        kind == "solver_only"
        and reference_constraints != candidate_constraints
    ):
        raise ValueError(
            "Solver-only comparisons require identical constraints"
        )

    if kind == "constraint_change":

        if reference_constraints or not candidate_constraints:
            raise ValueError(
                "Constraint-change comparisons require an "
                "original reference and a constrained candidate"
            )

    output = {
        "comparison_type": kind,
        "reference_status": baseline_result["status"],
        "candidate_status": improved_result["status"],
        "comparison_status": "unavailable",
        "reason": None,
        "objective_check_passed": None,

        "reference_metrics": {
            key: None
            for key in COMPARISON_METRICS
        },

        "candidate_metrics": {
            key: None
            for key in COMPARISON_METRICS
        },

        "absolute_changes": {
            key: None
            for key in COMPARISON_METRICS
        },

        "percentage_changes": {
            key: None
            for key in COMPARISON_METRICS
        },

        "reference_under_candidate_constraints": {
            key: None
            for key in VIOLATION_METRICS
        },
    }

    reference_metadata = baseline_result["metadata"]
    candidate_metadata = improved_result["metadata"]

    # Ensure both results use the same underlying model
    # and mathematical objective.
    for key in (
        "parameters",
        "initial_state",
        "time_grid_days",
        "numerical_settings",
        "objective",
    ):
        if (
            key not in reference_metadata
            or key not in candidate_metadata
            or reference_metadata[key]
            != candidate_metadata[key]
        ):
            raise ValueError(
                f"Comparison mismatch: {key}"
            )

    # Ignore optional metadata such as the bounds unit,
    # since the shared numerical settings already fix it.
    reference_bounds = {
        key: reference_metadata["bounds"][key]
        for key in ("lower", "upper")
    }

    candidate_bounds = {
        key: candidate_metadata["bounds"][key]
        for key in ("lower", "upper")
    }

    if reference_bounds != candidate_bounds:
        raise ValueError(
            "Comparison mismatch: bounds"
        )

    pairs = (
        (
            baseline_result,
            reference_constraints,
            "reference",
        ),
        (
            improved_result,
            candidate_constraints,
            "candidate",
        ),
    )

    verified_metrics = []

    # Verify completion, metadata and native feasibility.
    for result, expected_constraints, role in pairs:

        metadata = result["metadata"]

        if (
            metadata.get("constraints", {})
            != expected_constraints
        ):
            raise ValueError(
                f"{role} constraints do not match the plan"
            )

        diagnostics = result["diagnostics"]

        prescribed = (
            metadata["method"] == "traditional"
        )

        if prescribed:
            completed = (
                result["status"] == "evaluated_prescribed"
            )
        else:
            completed = result["converged"] is True

        if (
            not completed
            or result["trajectory"] is None
            or result["metrics"] is None
            or diagnostics.get("trajectory_status") != "complete"
            or diagnostics.get("evaluation_status") != "evaluated"
        ):
            output["reason"] = (
                f"{role} is not a completed evaluated result"
            )

            return output

        trajectory = result["trajectory"]

        trajectory_metadata = trajectory["metadata"]

        for key in (
            "parameters",
            "initial_state",
            "numerical_settings",
        ):
            if trajectory_metadata.get(key) != metadata[key]:
                raise ValueError(
                    f"{role} trajectory metadata mismatch: {key}"
                )

        if not np.array_equal(
            trajectory["time"],
            metadata["time_grid_days"],
        ):
            raise ValueError(
                f"{role} trajectory grid mismatch"
            )

        metrics = summarize(
            trajectory,
            metadata["objective"],
            reference_bounds,
            metadata["numerical_settings"],
            expected_constraints,
        )

        native_objective = result["objective_value"]

        if (
            native_objective is None
            or abs(
                native_objective
                - metrics["objective_value"]
            ) > tolerances["objective_tolerance"]
        ):
            output["reason"] = (
                f"{role} objective verification failed"
            )

            return output

        for key in VIOLATION_METRICS:

            value = metrics[key]

            if value is None:
                continue

            tolerance = (
                tolerances["fatigue_tolerance"]
                if key == "max_fatigue_violation"
                else tolerances["load_tolerance"]
            )

            if value > tolerance:
                output["reason"] = (
                    f"{role} violates its native constraints"
                )

                return output

        verified_metrics.append(metrics)

    reference_metrics, candidate_metrics = verified_metrics

    # Independently evaluate the original schedule
    # against the candidate's proposed restrictions.
    cross_metrics = summarize(
        baseline_result["trajectory"],
        reference_metadata["objective"],
        reference_bounds,
        reference_metadata["numerical_settings"],
        candidate_constraints,
    )

    output["reference_under_candidate_constraints"] = {
        key: cross_metrics[key]
        for key in VIOLATION_METRICS
    }

    for key in COMPARISON_METRICS:

        reference = reference_metrics[key]
        candidate = candidate_metrics[key]

        output["reference_metrics"][key] = reference

        output["candidate_metrics"][key] = candidate

        if reference is None or candidate is None:
            continue

        difference = candidate - reference

        output["absolute_changes"][key] = difference

        if reference > 0:
            output["percentage_changes"][key] = (
                100.0 * difference / reference
            )

    objective_change = output["absolute_changes"][
        "objective_value"
    ]

    objective_tolerance = tolerances[
        "objective_tolerance"
    ]

    if kind == "solver_only":

        output["objective_check_passed"] = bool(
            abs(objective_change)
            <= objective_tolerance
        )

    elif kind == "constraint_change":

        output["objective_check_passed"] = bool(
            objective_change <= objective_tolerance
        )

    output["comparison_status"] = "comparable"

    return output
