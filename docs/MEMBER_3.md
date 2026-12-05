

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

# Member 3: Improvement and Evaluation

**Status:** Exploratory technical implementation complete, tested and documented.  
**Completion date:** 2 December 2026.  
**Development branch:** `member-3-improvement`.

## Role and responsibilities

Member 3 extends the original optimization formulation, implements an alternative numerical solver, evaluates constraint feasibility, executes comparative experiments and prepares the proposed methodology, results and discussion.

The implementation reuses Member 1's shared mathematical simulator and Member 2's traditional and original FBSM implementations without modifying their source modules.

## Implemented improvement

The original fitness-fatigue model and penalized terminal objective are preserved.

Three additional constraints are implemented:

1. Maximum accumulated fatigue throughout the training horizon.
2. Prescribed recovery days with configurable maximum training load.
3. Maximum absolute training load changes between consecutive days.

The optimization uses SciPy Sequential Least Squares Quadratic Programming (SLSQP).

Exact affine state-response matrices and analytical objective gradients are used. Recovery requirements are represented by interval-specific upper bounds, while fatigue and daily load-change restrictions are represented by linear inequalities.

The resulting discrete problem has a strictly concave maximization objective and a convex feasible region.

## Implementation files

| File | Responsibility |
| --- | --- |
| `src/improvement.py` | Discrete optimization mathematics and constrained SLSQP |
| `src/evaluation.py` | Integrals, metrics, violations and matched comparisons |
| `scripts/member_3_demo.py` | Standalone optimization demonstration |
| `scripts/member_3_validation.py` | Original-problem numerical validation |
| `scripts/member_3_scenarios.py` | Forty-scenario experiment catalog |
| `scripts/member_3_analysis.py` | Comparative execution and result exports |
| `scripts/member_3_figures.py` | Research visualization |
| `tests/test_member_3_*.py` | Numerical and integration verification |
| `report/member_3.md` | Individual research contribution |

## Shared interfaces

```text
build_discrete_problem(
    time, parameters, initial_state, objective,
    bounds, constraints, numerical_settings
)

objective_value_and_gradient(problem, interval_load)

solve_improved(
    time, parameters, initial_state, objective,
    bounds, constraints, numerical_settings, options
)

summarize(
    trajectory, objective, bounds,
    numerical_settings, constraints=None
)

compare(
    baseline_result, improved_result, comparison_plan
)
```

The primary solver uses exact propagation and left-held controls on the daily grid from day 0 through day 128.

The final stored control repeats the last effective interval and does not create an additional decision variable.

See [the integration contract](INTEGRATION.md) for the input and result definitions.

## Primary constrained configuration

| Parameter | Athlete 1 | Athlete 2 |
| --- | ---: | ---: |
| Maximum fatigue | 1600 | 800 |
| Recovery frequency (days) | 7 | 7 |
| Maximum recovery load (%) | 20 | 20 |
| Maximum daily change (pp) | 30 | 30 |
| Objective penalty | 0.0003 | 0.0003 |

These settings are exploratory mathematical assumptions.

They are not medically validated thresholds.

## Numerical verification

- Original-problem validation: 24/24 paired trials passed.
- Maximum SLSQP control error against the discrete analytical solution: approximately 6.22e-13 percentage points.
- Maximum FBSM control error: approximately 4.66e-8 percentage points.
- All 40 comparative scenarios accepted.
- All 36 matched comparisons available.
- All 22 nested objective checks passed.
- Zero active constraint violations beyond tolerance.
- Full regression suite: 246 passed, 1 expected failure.

The existing strict expected failure is associated with Member 1's source-reproduction diagnostic.

## Main comparative findings

| Metric | Athlete 1 change | Athlete 2 change |
| --- | ---: | ---: |
| Final performance | -30.43% | -31.05% |
| Maximum fatigue | -27.27% | -23.56% |
| Cumulative load | -25.92% | -27.28% |
| Training efficiency | -6.09% | -5.18% |
| Objective value | -26.76% | -29.29% |
| Maximum daily load change | -45.98% | -61.08% |

Changes refer to the moderate constrained configuration relative to original FBSM.

Daily load-change constraints alone retain most original terminal performance but have negligible effects on maximum fatigue.

The combined constraints reduce modeled fatigue and training exposure at substantial terminal-performance costs.

FBSM is faster in seven of eight original-problem validation scenarios. SLSQP's principal contribution is flexible handling of the additional constraints.

## Reproduce the contribution

From the repository root using the existing virtual environment:

```powershell
python -m scripts.member_3_demo
python -m scripts.member_3_validation
python -m scripts.member_3_scenarios
python -m scripts.member_3_analysis
python -m scripts.member_3_figures
python -m pytest
```

The recorded execution environment is Python 3.13.3, NumPy 2.5.5 and SciPy 1.18.1.

The dependency lock is unchanged.

## Generated evidence

- [Numerical validation](../results/tables/member_3/solver_validation.csv)
- [Scenario catalog](../results/tables/member_3/scenario_catalog.json)
- [Comparative results](../results/tables/member_3/comparison_summary.csv)
- [Primary results](../results/tables/member_3/primary_results.csv)
- [Constraint trade-offs](../results/tables/member_3/constraint_tradeoffs.csv)
- [Constraint violations](../results/tables/member_3/constraint_violations.csv)
- [Run manifest](../results/tables/member_3/run_manifest.json)
- [Research figures](../results/figures/member_3/)
- [Individual report](../report/member_3.md)

## Technical handoff

The implemented optimizer, evaluation functions, experimental scripts, research outputs and report are available for integration review.

No additional dependency changes or modifications to the original research sources are required.

Outstanding academic and research decisions:

- Instructor approval of the main reference and healthcare-topic eligibility.
- Confirmation of the individual/team submission arrangement.
- Team acceptance of the exploratory constraints and comparison plan.
- Consolidation of the individual report sections into the final submission.
- Review of documented publisher-source reproduction discrepancies.
- Final integration-lead review and merge authorization.

The completed numerical work does not establish clinical effectiveness, physiological fatigue validity or injury prevention.
