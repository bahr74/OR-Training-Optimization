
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



def summarize(
    trajectory,
    objective,
    bounds,
    numerical_settings,
    constraints=None,
):
    """Calculate common training-program evaluation metrics.

    Uses the shared simulator's trajectory format and exact
    training load integration conventions.

    Does not modify the supplied trajectory.

    Supports optional maximum accumulated fatigue constraints.
    Continuous fatigue ceiling evaluation requires held controls.
    """

    # Validate additional improvement constraints.
    if constraints is None:
        constraints = {}

    if not isinstance(constraints, dict):
        raise ValueError(
            "constraints must be a dictionary or None"
        )

    supported_constraints = {
        "max_fatigue",
    }

    unknown_constraints = (
        set(constraints) - supported_constraints
    )

    if unknown_constraints:
        raise ValueError(
            f"Unsupported constraints: {unknown_constraints}"
        )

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

    # Validate the original objective definition.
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

    # Validate scenario-specific training load bounds.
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
        or metadata.get("numerical_settings") != numerical_settings
    ):
        raise ValueError(
            "Evaluation settings must match trajectory settings"
        )

    control = numerical_settings["control"]

    # Extract trajectory arrays.
    time = _real_vector(trajectory["time"], "time")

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

    # Exact load integrals.
    cumulative_load, squared_load = load_integrals(
        time,
        load,
        control,
    )

    # Terminal and peak state metrics.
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

    # Ignore unused endpoint controls.
    if control == "left":
        effective_load = load[:-1]

    elif control == "right":
        effective_load = load[1:]

    else:
        effective_load = load

    # Independently measure load-bound violations.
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

    # Daily load changes are defined for daily held controls.
    intervals = np.diff(time)

    if (
        control in ("left", "right")
        and np.all(intervals == 1.0)
    ):
        if effective_load.size > 1:
            max_daily_change = float(
                np.max(np.abs(np.diff(effective_load)))
            )
        else:
            max_daily_change = 0.0

    else:
        max_daily_change = None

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

        "lower_bound_violation": lower_violation,
        "upper_bound_violation": upper_violation,
        "max_bound_violation": max_bound_violation,
    }
