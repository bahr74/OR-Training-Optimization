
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

def _validate_solver_options(options, n):
    """Validate explicit SLSQP numerical options."""

    required = {
        "initial_control",
        "max_iterations",
        "ftol",
        "load_tolerance",
        "fatigue_tolerance",
    }

    if (
        not isinstance(options, dict)
        or set(options) != required
    ):
        raise ValueError(
            f"options must contain exactly {sorted(required)}"
        )

    validated = {}

    for name in (
        "ftol",
        "load_tolerance",
        "fatigue_tolerance",
    ):
        raw = np.asarray(options[name])

        if (
            raw.ndim != 0
            or raw.dtype.kind not in "iuf"
            or not np.isfinite(raw)
            or float(raw) <= 0
        ):
            raise ValueError(
                f"options.{name} must be a positive "
                "finite real scalar"
            )

        validated[name] = float(raw)

    iterations = options["max_iterations"]

    if (
        isinstance(iterations, (bool, np.bool_))
        or not isinstance(iterations, (int, np.integer))
        or iterations < 1
    ):
        raise ValueError(
            "max_iterations must be a positive integer"
        )

    validated["max_iterations"] = int(iterations)

    raw = np.asarray(options["initial_control"])

    if (
        raw.dtype.kind not in "iuf"
        or not np.all(np.isfinite(raw))
    ):
        raise ValueError(
            "initial_control must contain finite real values"
        )

    if raw.ndim == 0:
        initial = np.full(
            n,
            float(raw),
            dtype=float,
        )

    elif raw.shape == (n,):
        initial = raw.astype(float, copy=True)

    else:
        raise ValueError(
            "initial_control must be a scalar "
            "or contain one value per effective interval"
        )

    if np.any((initial < 0) | (initial > 100)):
        raise ValueError(
            "initial_control must be in [0, 100]"
        )

    validated["initial_control"] = initial

    return validated


def _evaluate_candidate(problem, interval_load):
    """Reconstruct and independently evaluate a candidate."""

    full_load = np.r_[
        interval_load,
        interval_load[-1],
    ]

    trajectory = simulate(
        problem["time"],
        full_load,
        problem["parameters"],
        problem["initial_state"],
        problem["numerical_settings"],
    )

    metrics = summarize(
        trajectory,
        problem["objective"],
        problem["bounds"],
        problem["numerical_settings"],
        constraints=problem["constraints"],
    )

    return trajectory, metrics


def _solution_is_feasible(metrics, options):
    """Check feasibility using separate physical units."""

    load_metrics = (
        "max_bound_violation",
        "max_recovery_violation",
        "max_daily_load_change_violation",
    )

    for key in load_metrics:

        violation = metrics[key]

        if (
            violation is not None
            and violation > options["load_tolerance"]
        ):
            return False

    fatigue_violation = metrics["max_fatigue_violation"]

    if (
        fatigue_violation is not None
        and fatigue_violation > options["fatigue_tolerance"]
    ):
        return False

    return True


def solve_improved(
    time,
    parameters,
    initial_state,
    objective,
    bounds,
    constraints,
    numerical_settings,
    options,
):
    """Solve the constrained training problem using SLSQP.

    Uses exact analytical objective gradients and linear
    constraints derived from the shared fitness-fatigue model.

    Solver success and independently evaluated feasibility
    are recorded separately.

    Returns the common optimizer result dictionary.
    """

    import platform
    from time import perf_counter

    import scipy
    from scipy.optimize import (
        minimize,
        Bounds,
        LinearConstraint,
    )

    start_time = perf_counter()

    # -----------------------------------------------
    # 1. Construct and validate the problem.
    # -----------------------------------------------

    problem = build_discrete_problem(
        time,
        parameters,
        initial_state,
        objective,
        bounds,
        constraints,
        numerical_settings,
    )

    n = problem["n_variables"]

    solver_options = _validate_solver_options(
        options,
        n,
    )

    lower = problem["lower_bounds"]
    upper = problem["upper_bounds"]

    # Zero ramp limit requires an entirely constant
    # schedule. Reduce this special case to one variable.
    constant_schedule = (
        problem["constraints"].get(
            "max_daily_load_change"
        ) == 0.0
    )

    objective_scale = 100.0
    variable_scale = 100.0

    metadata = {
        "method": "SLSQP",

        "objective": problem["objective"].copy(),

        "bounds": {
            **problem["bounds"],
            "unit": "percent",
        },

        "constraints": problem["constraints"],

        "parameters": problem["parameters"].copy(),

        "initial_state": problem["initial_state"].copy(),

        "time_grid_days": problem["time"].tolist(),

        "numerical_settings": (
            problem["numerical_settings"].copy()
        ),

        "solver_options": {
            "initial_control": (
                solver_options["initial_control"].tolist()
            ),
            "max_iterations": solver_options["max_iterations"],
            "ftol": solver_options["ftol"],
            "load_tolerance": solver_options["load_tolerance"],
            "fatigue_tolerance": (
                solver_options["fatigue_tolerance"]
            ),
        },

        "scaling": {
            "decision_variable_scale": variable_scale,
            "objective_scale": objective_scale,
            "constraint_row_scaling": True,
        },

        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },

        "discretization": (
            "exact state propagation; "
            "left-held interval control"
        ),
    }

    diagnostics = {
        "solver_called": False,
        "solver_success": None,
        "solver_status_code": None,
        "solver_message": None,
        "function_evaluations": None,
        "gradient_evaluations": None,
        "solver_runtime_seconds": None,
        "initialization": None,
        "initial_control_used": None,
        "initial_objective_value": None,
        "independently_feasible": None,
        "objective_consistent": None,
        "objective_discrepancy": None,
        "evaluation_status": "not_evaluated",
        "trajectory_status": "unavailable",
        "constant_schedule_reduction": constant_schedule,
    }

    def make_result(
        trajectory,
        metrics,
        converged,
        status,
        iterations,
    ):
        """Assemble the common optimizer result."""

        diagnostics["runtime_seconds"] = (
            perf_counter() - start_time
        )

        return {
            "trajectory": trajectory,

            "objective_value": (
                metrics["objective_value"]
                if metrics is not None
                else None
            ),

            "metrics": metrics,
            "converged": bool(converged),
            "status": status,
            "iterations": iterations,
            "diagnostics": diagnostics,
            "metadata": metadata,
        }

    # -----------------------------------------------
    # 2. Check feasibility of the minimum-load schedule.
    # -----------------------------------------------

    minimum_load = lower.copy()

    _, minimum_metrics = _evaluate_candidate(
        problem,
        minimum_load,
    )

    diagnostics["minimum_load_max_fatigue"] = (
        minimum_metrics["max_fatigue"]
    )

    if not _solution_is_feasible(
        minimum_metrics,
        solver_options,
    ):
        diagnostics["independently_feasible"] = False

        diagnostics["solver_message"] = (
            "The minimum-load schedule violates "
            "the specified constraints. No feasible "
            "schedule exists within the current model."
        )

        diagnostics["infeasibility_witness"] = {
            "max_fatigue_violation": (
                minimum_metrics["max_fatigue_violation"]
            ),
            "max_bound_violation": (
                minimum_metrics["max_bound_violation"]
            ),
            "max_recovery_violation": (
                minimum_metrics["max_recovery_violation"]
            ),
            "max_daily_load_change_violation": (
                minimum_metrics[
                    "max_daily_load_change_violation"
                ]
            ),
        }

        return make_result(
            None,
            None,
            False,
            "infeasible_problem",
            0,
        )

    # -----------------------------------------------
    # 3. Prepare a feasible initial schedule.
    # -----------------------------------------------

    requested_initial = (
        solver_options["initial_control"]
    )

    initial_load = np.clip(
        requested_initial,
        lower,
        upper,
    )

    if constant_schedule:

        common_lower = float(np.max(lower))
        common_upper = float(np.min(upper))

        common_initial = float(
            np.clip(
                np.mean(initial_load),
                common_lower,
                common_upper,
            )
        )

        initial_load = np.full(
            n,
            common_initial,
        )

    _, initial_metrics = _evaluate_candidate(
        problem,
        initial_load,
    )

    if _solution_is_feasible(
        initial_metrics,
        solver_options,
    ):
        diagnostics["initialization"] = (
            "requested_control_projected_to_bounds"
        )

    else:
        initial_load = minimum_load.copy()
        initial_metrics = minimum_metrics

        diagnostics["initialization"] = (
            "minimum_load_feasible_fallback"
        )

    diagnostics["initial_control_used"] = (
        initial_load.tolist()
    )

    diagnostics["initial_objective_value"] = (
        initial_metrics["objective_value"]
    )

    # -----------------------------------------------
    # 4. Scale the decision variables.
    # -----------------------------------------------

    matrix = problem["constraint_matrix"]
    rhs = problem["constraint_upper"]

    if constant_schedule:

        reduced_lower = np.array(
            [np.max(lower)],
            dtype=float,
        )

        reduced_upper = np.array(
            [np.min(upper)],
            dtype=float,
        )

        reduced_initial = np.array(
            [initial_load[0]],
            dtype=float,
        )

        # For w_i = q, each constraint becomes
        # sum(row coefficients) * q <= rhs.
        matrix = np.sum(
            matrix,
            axis=1,
            keepdims=True,
        )

    else:
        reduced_lower = lower.copy()
        reduced_upper = upper.copy()
        reduced_initial = initial_load.copy()

    def expand_control(x):
        """Convert scaled variables to physical loads."""

        physical = np.asarray(
            x,
            dtype=float,
        ) * variable_scale

        if constant_schedule:
            return np.full(
                n,
                physical[0],
            )

        return physical

    def minimized_objective(x):
        """SciPy minimizes the negative original objective."""

        load = expand_control(x)

        value, _ = objective_value_and_gradient(
            problem,
            load,
        )

        return -value / objective_scale

    def minimized_gradient(x):
        """Analytical gradient with scaling chain rule."""

        load = expand_control(x)

        _, gradient = objective_value_and_gradient(
            problem,
            load,
        )

        if constant_schedule:
            gradient = np.array(
                [np.sum(gradient)],
                dtype=float,
            )

        return (
            -gradient
            * variable_scale
            / objective_scale
        )

    scaled_bounds = Bounds(
        reduced_lower / variable_scale,
        reduced_upper / variable_scale,
    )

    scaled_initial = (
        reduced_initial / variable_scale
    )

    # -----------------------------------------------
    # 5. Construct SciPy linear constraints.
    # -----------------------------------------------

    scipy_constraints = []

    if matrix.shape[0] > 0:

        # Remove constant rows already checked by the
        # minimum-load feasibility test.
        active_rows = np.any(
            matrix != 0.0,
            axis=1,
        )

        active_matrix = matrix[active_rows]
        active_rhs = rhs[active_rows]

        if active_matrix.shape[0] > 0:

            scaled_matrix = (
                active_matrix * variable_scale
            )

            row_scale = np.maximum(
                1.0,
                np.maximum(
                    np.max(
                        np.abs(scaled_matrix),
                        axis=1,
                    ),
                    np.abs(active_rhs),
                ),
            )

            scaled_matrix = (
                scaled_matrix / row_scale[:, None]
            )

            scaled_rhs = active_rhs / row_scale

            if (
                not np.all(np.isfinite(scaled_matrix))
                or not np.all(np.isfinite(scaled_rhs))
            ):
                raise ValueError(
                    "Non-finite scaled constraints"
                )

            scipy_constraints.append(
                LinearConstraint(
                    scaled_matrix,
                    lb=-np.inf,
                    ub=scaled_rhs,
                )
            )

    # -----------------------------------------------
    # 6. Execute SLSQP.
    # -----------------------------------------------

    # If all decision variables are fixed, there is
    # exactly one possible schedule. No optimizer call
    # is necessary after verifying its feasibility.
    all_variables_fixed = np.array_equal(
        reduced_lower,
        reduced_upper,
    )

    if all_variables_fixed:

        if constant_schedule:
            final_load = np.full(
                n,
                reduced_lower[0],
            )
        else:
            final_load = reduced_lower.copy()

        solver_success = True
        iterations = 0

        diagnostics["solver_message"] = (
            "All decision variables are fixed; "
            "SLSQP execution was not required."
        )

    else:

        diagnostics["solver_called"] = True

        solver_start = perf_counter()

        result = minimize(
            fun=minimized_objective,

            x0=scaled_initial,

            jac=minimized_gradient,

            method="SLSQP",

            bounds=scaled_bounds,

            constraints=scipy_constraints,

            options={
                "maxiter": (
                    solver_options["max_iterations"]
                ),
                "ftol": solver_options["ftol"],
                "disp": False,
            },
        )

        diagnostics["solver_runtime_seconds"] = (
            perf_counter() - solver_start
        )

        solver_success = bool(result.success)
        iterations = int(result.nit)

        diagnostics["solver_success"] = solver_success

        diagnostics["solver_status_code"] = int(
            result.status
        )

        diagnostics["solver_message"] = str(
            result.message
        )

        diagnostics["function_evaluations"] = int(
            result.nfev
        )

        diagnostics["gradient_evaluations"] = int(
            result.njev
        )

        candidate = np.asarray(result.x)

        if (
            candidate.shape != scaled_initial.shape
            or not np.all(np.isfinite(candidate))
        ):
            return make_result(
                None,
                None,
                False,
                "invalid_solver_iterate",
                iterations,
            )

        final_load = expand_control(candidate)

    # -----------------------------------------------
    # 7. Independently verify the returned solution.
    # -----------------------------------------------

    # Do not silently clip the optimized schedule.
    if (
        not np.all(np.isfinite(final_load))
        or np.any(final_load < 0.0)
        or np.any(final_load > 100.0)
    ):
        return make_result(
            None,
            None,
            False,
            "invalid_solver_iterate",
            iterations,
        )

    trajectory, metrics = _evaluate_candidate(
        problem,
        final_load,
    )

    feasible = _solution_is_feasible(
        metrics,
        solver_options,
    )

    matrix_objective, _ = (
        objective_value_and_gradient(
            problem,
            final_load,
        )
    )

    objective_discrepancy = abs(
        matrix_objective
        - metrics["objective_value"]
    )

    objective_consistent = bool(
        np.isclose(
            matrix_objective,
            metrics["objective_value"],
            rtol=1e-10,
            atol=1e-8,
        )
    )

    diagnostics["independently_feasible"] = feasible

    diagnostics["objective_consistent"] = (
        objective_consistent
    )

    diagnostics["objective_discrepancy"] = (
        float(objective_discrepancy)
    )

    diagnostics["evaluation_status"] = "evaluated"

    diagnostics["max_constraint_violation_pct"] = max(
        metrics["max_bound_violation"],
        metrics["max_recovery_violation"] or 0.0,
        metrics["max_daily_load_change_violation"] or 0.0,
    )

    diagnostics["max_fatigue_violation_au"] = (
        metrics["max_fatigue_violation"]
    )

    converged = (
        solver_success
        and feasible
        and objective_consistent
    )

    if converged:

        status = "converged"

        diagnostics["trajectory_status"] = "complete"

    else:

        diagnostics["trajectory_status"] = (
            "complete_for_last_nonconverged_iterate"
        )

        if not objective_consistent:
            status = "objective_verification_failed"

        elif not feasible:
            status = "constraint_verification_failed"

        elif diagnostics["solver_status_code"] == 9:
            status = "maximum_iterations_reached"

        else:
            status = "solver_failed"

    return make_result(
        trajectory,
        metrics,
        converged,
        status,
        iterations,
    )
