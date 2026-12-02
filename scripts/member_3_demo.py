
"""Preliminary demonstration of Member 3's SLSQP optimizer."""

import numpy as np

from src.model import athlete_parameters
from src.improvement import solve_improved


def main():

    time = np.arange(129, dtype=float)

    parameters = athlete_parameters("athlete_1")

    initial_state = {
        "fitness": 0.0,
        "fatigue": 0.0,
        "performance_offset": 0.0,
    }

    objective = {
        "A": 0.0003,
        "definition": (
            "terminal_fitness_minus_fatigue_minus_squared_load_integral"
        ),
    }

    bounds = {
        "lower": 0.0,
        "upper": 100.0,
    }

    constraints = {
        "max_fatigue": 1600.0,
        "recovery_days": list(range(7, 129, 7)),
        "recovery_max_load": 20.0,
        "max_daily_load_change": 30.0,
    }

    numerical_settings = {
        "method": "exact",
        "control": "left",
        "time_unit": "day",
        "load_unit": "percent",
        "state_unit": "arbitrary",
    }

    options = {
        "initial_control": 50.0,
        "max_iterations": 1000,
        "ftol": 1e-11,
        "load_tolerance": 1e-6,
        "fatigue_tolerance": 1e-6,
    }

    result = solve_improved(
        time,
        parameters,
        initial_state,
        objective,
        bounds,
        constraints,
        numerical_settings,
        options,
    )

    print("=" * 60)
    print("MEMBER 3 - CONSTRAINED SLSQP OPTIMIZATION")
    print("=" * 60)

    print(f"Converged: {result['converged']}")
    print(f"Status: {result['status']}")
    print(f"Iterations: {result['iterations']}")

    diagnostics = result["diagnostics"]

    print(
        f"Solver message: "
        f"{diagnostics['solver_message']}"
    )

    print(
        f"Total runtime: "
        f"{diagnostics['runtime_seconds']:.6f} seconds"
    )

    metrics = result["metrics"]

    if metrics is None:
        print("No evaluated solution is available.")
        return

    print("-" * 60)

    fields = [
        ("Final performance", "final_performance"),
        ("Final fitness", "final_fitness"),
        ("Final fatigue", "final_fatigue"),
        ("Maximum fatigue", "max_fatigue"),
        ("Cumulative load", "cumulative_load"),
        ("Training efficiency", "training_efficiency"),
        ("Objective value", "objective_value"),
        ("Maximum daily change", "max_daily_load_change"),
        ("Bound violation", "max_bound_violation"),
        ("Fatigue violation", "max_fatigue_violation"),
        ("Recovery violation", "max_recovery_violation"),
        (
            "Daily change violation",
            "max_daily_load_change_violation",
        ),
    ]

    for label, key in fields:

        value = metrics[key]

        if value is None:
            print(f"{label:<28}: N/A")

        else:
            print(f"{label:<28}: {value:.10f}")

    print("=" * 60)


if __name__ == "__main__":
    main()
