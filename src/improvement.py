
"""Member 3: constrained training optimization using SLSQP.

The discrete optimization mathematics uses the exact
fitness-fatigue dynamics and left-held interval controls.
"""

import numpy as np

from src.model import simulate
from src.evaluation import summarize


def _state_response_matrix(intervals, tau, gain):
    """Construct the exact state-response matrix.

    For n effective training intervals, the matrix
    has shape (n + 1, n).

    Each column describes the contribution of one
    interval's training load to subsequent states.
    """

    n = len(intervals)

    with np.errstate(
        over="raise",
        invalid="raise",
        divide="raise",
    ):
        try:
            z = intervals / tau

            decay = np.exp(-z)

            # Stable computation of (1 - exp(-z)) / z.
            phi = np.divide(
                -np.expm1(-z),
                z,
                out=np.ones_like(z),
                where=z != 0,
            )

            response = gain * intervals * phi

            matrix = np.zeros(
                (n + 1, n),
                dtype=float,
            )

            for i in range(n):

                matrix[i + 1] = (
                    decay[i] * matrix[i]
                )

                matrix[i + 1, i] = response[i]

        except FloatingPointError as exc:
            raise ValueError(
                "State-response matrix exceeded "
                "the finite numerical range"
            ) from exc

    if not np.all(np.isfinite(matrix)):
        raise ValueError(
            "Non-finite state-response matrix"
        )

    return matrix


def build_discrete_problem(
    time,
    parameters,
    initial_state,
    objective,
    bounds,
    constraints,
    numerical_settings,
):
    """Construct the discrete constrained optimization problem.

    The decision variables are the effective left-held
    interval loads, excluding the terminal placeholder.

    The original objective is represented as:

        J(w) = constant + g @ w - A * sum(h * w**2)

    Additional linear inequalities are represented as:

        constraint_matrix @ w <= constraint_upper

    Recovery-day constraints are enforced through
    interval-specific upper bounds.

    This function constructs the mathematical problem.
    It does not execute the optimizer.
    """

    # Require the shared optimization convention.
    if (
        not isinstance(numerical_settings, dict)
        or numerical_settings.get("control") != "left"
    ):
        raise ValueError(
            "Discrete optimization requires "
            "left-held controls"
        )

    raw_time = np.asarray(time)

    if raw_time.ndim != 1 or raw_time.size < 2:
        raise ValueError(
            "time must contain at least two nodes"
        )

    # Reuse the shared simulator to validate the model
    # and calculate the zero-load state offsets.
    zero_trajectory = simulate(
        raw_time,
        np.zeros(raw_time.size, dtype=float),
        parameters,
        initial_state,
        numerical_settings,
    )

    # Reuse the shared evaluator to validate objective,
    # bounds and additional constraint definitions.
    validation_metrics = summarize(
        zero_trajectory,
        objective,
        bounds,
        numerical_settings,
        constraints=constraints,
    )

    grid = zero_trajectory["time"].copy()
    intervals = np.diff(grid)
    n = len(intervals)

    # Use normalized parameters from the simulator.
    metadata = zero_trajectory["metadata"]

    pars = metadata["parameters"].copy()
    state = metadata["initial_state"].copy()
    settings = metadata["numerical_settings"].copy()

    penalty = float(objective["A"])
    lower = float(bounds["lower"])
    upper = float(bounds["upper"])

    # Exact fitness and fatigue response matrices.
    fitness_matrix = _state_response_matrix(
        intervals,
        pars["tau1"],
        pars["k1"],
    )

    fatigue_matrix = _state_response_matrix(
        intervals,
        pars["tau2"],
        pars["k2"],
    )

    # State components resulting from initial conditions.
    fitness_offset = (
        zero_trajectory["fitness"].copy()
    )

    fatigue_offset = (
        zero_trajectory["fatigue"].copy()
    )

    # Original objective coefficients.
    objective_linear = (
        fitness_matrix[-1]
        - fatigue_matrix[-1]
    )

    objective_constant = float(
        fitness_offset[-1]
        - fatigue_offset[-1]
    )

    if (
        not np.isfinite(objective_constant)
        or not np.all(np.isfinite(objective_linear))
    ):
        raise ValueError(
            "Non-finite objective coefficients"
        )

    # Original interval-specific load bounds.
    lower_bounds = np.full(
        n,
        lower,
        dtype=float,
    )

    upper_bounds = np.full(
        n,
        upper,
        dtype=float,
    )

    constraint_rows = []
    constraint_limits = []
    constraint_labels = []

    normalized_constraints = {}

    # -----------------------------------------------
    # Constraint 1: maximum accumulated fatigue.
    # -----------------------------------------------

    fatigue_limit = validation_metrics["fatigue_limit"]

    if fatigue_limit is not None:

        normalized_constraints["max_fatigue"] = (
            fatigue_limit
        )

        # u = fatigue_offset + fatigue_matrix @ w
        #
        # Therefore:
        # fatigue_matrix @ w <=
        #     fatigue_limit - fatigue_offset

        constraint_rows.append(
            fatigue_matrix.copy()
        )

        constraint_limits.append(
            fatigue_limit - fatigue_offset
        )

        constraint_labels.extend(
            f"fatigue_node_{i}"
            for i in range(n + 1)
        )

    # -----------------------------------------------
    # Constraint 2: prescribed recovery days.
    # -----------------------------------------------

    recovery_days = validation_metrics["recovery_days"]
    recovery_limit = validation_metrics["recovery_max_load"]

    if recovery_days is not None:

        normalized_constraints["recovery_days"] = (
            recovery_days.copy()
        )

        normalized_constraints["recovery_max_load"] = (
            recovery_limit
        )

        # Convert one-based training days
        # to zero-based interval indices.
        recovery_indices = (
            np.asarray(recovery_days, dtype=int) - 1
        )

        upper_bounds[recovery_indices] = np.minimum(
            upper_bounds[recovery_indices],
            recovery_limit,
        )

    # -----------------------------------------------
    # Constraint 3: maximum daily load change.
    # -----------------------------------------------

    daily_limit = validation_metrics[
        "daily_load_change_limit"
    ]

    if daily_limit is not None:

        normalized_constraints[
            "max_daily_load_change"
        ] = daily_limit

        if n > 1:

            difference_matrix = np.diff(
                np.eye(n, dtype=float),
                axis=0,
            )

            # Upper limit on increases:
            #     w[i+1] - w[i] <= daily_limit
            constraint_rows.append(
                difference_matrix
            )

            constraint_limits.append(
                np.full(n - 1, daily_limit)
            )

            constraint_labels.extend(
                f"load_increase_day_{i}"
                for i in range(2, n + 1)
            )

            # Upper limit on decreases:
            #     w[i] - w[i+1] <= daily_limit
            constraint_rows.append(
                -difference_matrix
            )

            constraint_limits.append(
                np.full(n - 1, daily_limit)
            )

            constraint_labels.extend(
                f"load_decrease_day_{i}"
                for i in range(2, n + 1)
            )

    # Combine additional linear inequalities.
    if constraint_rows:

        constraint_matrix = np.vstack(
            constraint_rows
        )

        constraint_upper = np.concatenate(
            constraint_limits
        )

    else:

        constraint_matrix = np.empty(
            (0, n),
            dtype=float,
        )

        constraint_upper = np.empty(
            0,
            dtype=float,
        )

    if (
        not np.all(np.isfinite(constraint_matrix))
        or not np.all(np.isfinite(constraint_upper))
    ):
        raise ValueError(
            "Non-finite linear constraint coefficients"
        )

    return {
        "time": grid,
        "intervals": intervals,
        "n_variables": n,

        "parameters": pars,
        "initial_state": state,
        "numerical_settings": settings,

        "objective": {
            "A": penalty,
            "definition": objective["definition"],
        },

        "bounds": {
            "lower": lower,
            "upper": upper,
        },

        "constraints": normalized_constraints,

        "fitness_matrix": fitness_matrix,
        "fatigue_matrix": fatigue_matrix,

        "fitness_offset": fitness_offset,
        "fatigue_offset": fatigue_offset,

        "objective_linear": objective_linear,
        "objective_constant": objective_constant,

        "lower_bounds": lower_bounds,
        "upper_bounds": upper_bounds,

        "constraint_matrix": constraint_matrix,
        "constraint_upper": constraint_upper,
        "constraint_labels": constraint_labels,
    }


def objective_value_and_gradient(
    problem,
    interval_load,
):
    """Evaluate the original maximization objective
    and its exact analytical gradient.

    Loads need not satisfy the optimization bounds
    when evaluating this mathematical expression.

    SLSQP will receive the negative objective
    and negative gradient in the solver stage.
    """

    raw = np.asarray(interval_load)

    if (
        raw.ndim != 1
        or raw.dtype.kind not in "iuf"
        or not np.all(np.isfinite(raw))
    ):
        raise ValueError(
            "interval_load must be a finite real vector"
        )

    load = raw.astype(float, copy=True)

    if load.shape != (problem["n_variables"],):
        raise ValueError(
            "interval_load must contain one value "
            "per effective training interval"
        )

    intervals = problem["intervals"]
    penalty = problem["objective"]["A"]

    linear = problem["objective_linear"]
    constant = problem["objective_constant"]

    with np.errstate(
        over="raise",
        invalid="raise",
    ):
        try:
            value = (
                constant
                + np.dot(linear, load)
                - penalty * np.dot(
                    intervals,
                    load**2,
                )
            )

            gradient = (
                linear
                - 2.0 * penalty * intervals * load
            )

        except FloatingPointError as exc:
            raise ValueError(
                "Objective calculation exceeded "
                "the finite numerical range"
            ) from exc

    if (
        not np.isfinite(value)
        or not np.all(np.isfinite(gradient))
    ):
        raise ValueError(
            "Non-finite objective value or gradient"
        )

    return float(value), gradient
