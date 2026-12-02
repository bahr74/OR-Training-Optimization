
"""Reproducible experimental scenario catalog for Member 3.

All scenarios use the shared exact fitness-fatigue model.

Additional constraints are exploratory mathematical
assumptions, not clinically validated limits.
"""

import json

from copy import deepcopy
from pathlib import Path

from src.model import athlete_parameters

from scripts.member_3_validation import (
    TIME,
    INITIAL_STATE,
    SETTINGS,
    OBJECTIVE_DEFINITION,
    FBSM_OPTIONS,
    SLSQP_OPTIONS,
)


ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = (
    ROOT / "results" / "tables" / "member_3"
)

ATHLETES = (
    "athlete_1",
    "athlete_2",
)

PRIMARY_PENALTY = 0.0003

PRIMARY_BOUNDS = {
    "lower": 0.0,
    "upper": 100.0,
}


def prescribed_recovery_days(interval):
    """Return one-based periodic recovery days."""

    if (
        isinstance(interval, bool)
        or not isinstance(interval, int)
        or interval < 1
        or interval > len(TIME) - 1
    ):
        raise ValueError(
            "Recovery interval must be a valid positive integer"
        )

    return list(
        range(interval, len(TIME), interval)
    )


def reference_fatigue(athlete_id):
    """Return the constant maximum-load fatigue equilibrium."""

    parameters = athlete_parameters(athlete_id)

    return (
        parameters["k2"]
        * parameters["tau2"]
        * PRIMARY_BOUNDS["upper"]
    )


def combined_constraints(athlete_id, strict=False):
    """Return a proposed combined constraint configuration."""

    fatigue_reference = reference_fatigue(
        athlete_id
    )

    if strict:
        return {
            "max_fatigue": 0.6 * fatigue_reference,

            "recovery_days": (
                prescribed_recovery_days(7)
            ),

            "recovery_max_load": 10.0,

            "max_daily_load_change": 20.0,
        }

    return {
        "max_fatigue": 0.8 * fatigue_reference,

        "recovery_days": (
            prescribed_recovery_days(7)
        ),

        "recovery_max_load": 20.0,

        "max_daily_load_change": 30.0,
    }


def make_scenario(
    athlete_id,
    name,
    method,
    family,
    penalty=PRIMARY_PENALTY,
    constraints=None,
    reference=None,
    primary=False,
):
    """Construct an independently configurable scenario."""

    return {
        "scenario_id": f"{athlete_id}_{name}",
        "athlete_id": athlete_id,
        "method": method,
        "family": family,

        "objective": {
            "A": float(penalty),
            "definition": OBJECTIVE_DEFINITION,
        },

        "bounds": PRIMARY_BOUNDS.copy(),

        "constraints": (
            deepcopy(constraints)
            if constraints is not None
            else {}
        ),

        "reference_id": (
            f"{athlete_id}_{reference}"
            if reference is not None
            else None
        ),

        "primary": primary,
    }


def build_scenarios():
    """Build all baseline and constrained experiments."""

    scenarios = []

    for athlete_id in ATHLETES:

        def add(name, method, family, **kwargs):
            scenarios.append(
                make_scenario(
                    athlete_id,
                    name,
                    method,
                    family,
                    **kwargs,
                )
            )

        # -------------------------------------------
        # 1. Original baseline and solver controls.
        # -------------------------------------------

        add(
            "traditional",
            "traditional",
            "baseline",
            primary=True,
        )

        add(
            "fbsm_original",
            "FBSM",
            "baseline",
            primary=True,
        )

        add(
            "slsqp_original",
            "SLSQP",
            "baseline",
            primary=True,
        )

        # -------------------------------------------
        # 2. Fatigue ceiling sensitivity.
        # -------------------------------------------

        fatigue_reference = reference_fatigue(
            athlete_id
        )

        for fraction in (90, 80, 70, 60):

            add(
                f"fatigue_{fraction}",
                "SLSQP",
                "fatigue_sensitivity",
                constraints={
                    "max_fatigue": (
                        fatigue_reference
                        * fraction / 100.0
                    ),
                },
                reference="slsqp_original",
            )

        # -------------------------------------------
        # 3. Recovery-day sensitivity.
        # -------------------------------------------

        recovery_settings = (
            (7, 20),
            (7, 10),
            (7, 0),
            (5, 20),
        )

        for interval, limit in recovery_settings:

            add(
                f"recovery_{interval}d_{limit}pct",
                "SLSQP",
                "recovery_sensitivity",
                constraints={
                    "recovery_days": (
                        prescribed_recovery_days(
                            interval
                        )
                    ),
                    "recovery_max_load": float(limit),
                },
                reference="slsqp_original",
            )

        # -------------------------------------------
        # 4. Daily load-change sensitivity.
        # -------------------------------------------

        for limit in (30, 20, 10):

            add(
                f"daily_change_{limit}",
                "SLSQP",
                "daily_change_sensitivity",
                constraints={
                    "max_daily_load_change": float(limit),
                },
                reference="slsqp_original",
            )

        # -------------------------------------------
        # 5. Combined improvement configurations.
        # -------------------------------------------

        add(
            "combined_moderate",
            "SLSQP",
            "combined",
            constraints=combined_constraints(
                athlete_id
            ),
            reference="slsqp_original",
            primary=True,
        )

        add(
            "combined_strict",
            "SLSQP",
            "combined",
            constraints=combined_constraints(
                athlete_id,
                strict=True,
            ),
            reference="slsqp_original",
        )

        # -------------------------------------------
        # 6. Objective penalty sensitivity.
        #
        # Each constrained case is compared with
        # an original problem using the same A.
        # -------------------------------------------

        for tag, penalty in (
            ("a0p0001", 0.0001),
            ("a0p001", 0.001),
        ):

            reference_name = f"original_{tag}"

            add(
                reference_name,
                "SLSQP",
                "penalty_sensitivity",
                penalty=penalty,
            )

            add(
                f"combined_{tag}",
                "SLSQP",
                "penalty_sensitivity",
                penalty=penalty,
                constraints=combined_constraints(
                    athlete_id
                ),
                reference=reference_name,
            )

    return scenarios


def build_catalog():
    """Return the scenarios and shared experiment settings."""

    return {
        "experiment": "member_3_comparative_analysis",

        "design_status": "exploratory",

        "time_grid_days": TIME.tolist(),

        "initial_state": deepcopy(INITIAL_STATE),

        "numerical_settings": deepcopy(SETTINGS),

        "fbsm_options": deepcopy(FBSM_OPTIONS),

        "slsqp_options": deepcopy(SLSQP_OPTIONS),

        "fatigue_reference_definition": (
            "k2 * tau2 * maximum_training_load"
        ),

        "recovery_day_numbering": (
            "one-based effective training intervals"
        ),

        "comparison_policy": (
            "Compare constrained solutions against "
            "the original SLSQP solution with identical "
            "athlete, objective, bounds and numerical settings."
        ),

        "limitations": (
            "The constraints are exploratory mathematical "
            "assumptions without clinical validation."
        ),

        "scenarios": build_scenarios(),
    }


def export_catalog(path):
    """Export the complete experiment configuration as JSON."""

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with path.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            build_catalog(),
            file,
            indent=2,
            allow_nan=False,
        )

    return path


def main():
    """Generate the reproducible experiment catalog."""

    catalog = build_catalog()
    scenarios = catalog["scenarios"]

    print("=" * 72)
    print("MEMBER 3 - EXPERIMENTAL SCENARIO CATALOG")
    print("=" * 72)

    for athlete_id in ATHLETES:

        athlete_scenarios = [
            scenario
            for scenario in scenarios
            if scenario["athlete_id"] == athlete_id
        ]

        print(
            f"\n{athlete_id}: "
            f"{len(athlete_scenarios)} scenarios"
        )

        for scenario in athlete_scenarios:

            print(
                f"  {scenario['scenario_id']:<42} "
                f"{scenario['method']}"
            )

    output_path = export_catalog(
        OUTPUT_DIR / "scenario_catalog.json"
    )

    print("\n" + "=" * 72)

    print(f"Total scenarios: {len(scenarios)}")
    print(f"Catalog: {output_path}")


if __name__ == "__main__":
    main()
