

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

# Project overview

## Research question

How can training loads be optimized to balance modeled fitness, accumulated fatigue, terminal performance and practical scheduling restrictions?

The project is based on Yang and Lin (2025), who formulate athletic training optimization using Optimal Control Theory (OCT), a fitness-fatigue model and the Forward-Backward Sweep Method (FBSM).

The proposed extension uses SLSQP to enforce additional constraints while retaining the original model and objective.

## University requirements

The university project statement requires an individual healthcare operations research mini paper, an approved recent reference, a baseline implementation, a meaningful individual improvement, comparative evaluation, Python code and the main reference.

The deadline is 28 December 2026, week 11.

The selected paper was published in 2025.

Team 4, the reference and OCT/Python–SciPy methodology are approved according to the owner-supplied instructor table. Individual contributions remain explicitly documented; clinical validation is not established.

User authorization of exploratory implementation is not equivalent to academic approval.

## Technical scope

The project includes:

- Original research and supplementary data analysis.
- Exact mathematical simulation.
- Traditional prescribed training.
- Original FBSM optimization.
- Constrained SLSQP optimization.
- Independent metric and constraint evaluation.
- Parameter sensitivity and comparative analysis.
- Reproducible figures, tables and reports.

Five authorized bonus extensions now add Pareto LP, robust SLSQP, rolling adaptation, optimizer surrogates and a local dashboard. Real wearable integration and clinical injury prediction remain outside scope.

## Team responsibilities

| Member | Contribution |
| --- | --- |
| Member 1 | Research model, data preparation, simulation and integration |
| Member 2 | Traditional schedule, original FBSM and baseline validation |
| Member 3 | Constrained optimization, comparison and sensitivity analysis |

All three individual technical contributions are implemented and documented.

## Shared numerical methodology

The primary experiments use a 128-day training horizon, 129 time nodes, 128 effective left-held controls, exact state propagation and zero original initial states.

Training loads use percentage points, and fitness, fatigue and performance use arbitrary model units.

The original objective maximizes terminal fitness minus terminal fatigue minus a squared-load integral penalty.

The proposed extension adds fatigue ceilings, prescribed recovery days and daily training load-change limits.

See [the integration contract](INTEGRATION.md) and [mathematical notes](MODEL_MATHEMATICS.md).

## Recorded evidence

| Validation category | Result |
| --- | --- |
| Original supplementary workbook | 21 sheets, 2709 observations |
| Original FBSM scenarios | 8 converged |
| Cross-solver validation | 24/24 passed |
| Comparative experiments | 40/40 accepted |
| Matched comparisons | 36/36 available |
| Nested objective consistency | 22/22 passed |
| Regression suite | 286 passed, 1 strict expected source-reproduction failure |
| Member 3 research figures | 9 |

## Main comparative findings

SLSQP reproduces the original discrete optimum when the additional constraints are disabled.

The proposed moderate combined configuration reduces maximum fatigue by approximately 27.27% for Athlete 1 and 23.56% for Athlete 2 relative to original FBSM.

The corresponding terminal-performance reductions are approximately 30.43% and 31.05%.

Daily load-change constraints alone retain most original terminal performance but barely reduce peak fatigue.

The improvement is the explicit representation and enforcement of additional scheduling requirements.

It is not a claim of unconditional superiority or higher unconstrained performance.

## Reports and research outputs

- [Member 1 report](../report/member_1.md)
- [Member 2 report](../report/member_2.md)
- [Member 3 report](../report/member_3.md)
- [Primary comparative results](../results/tables/member_3/primary_results.csv)
- [Complete experimental results](../results/tables/member_3/comparison_summary.csv)
- [Numerical validation](../results/tables/member_3/solver_validation.csv)

## Limitations and remaining requirements

All model outputs and supplementary trajectories are simulated.

Source reproduction discrepancies remain documented. The existing strict expected failure preserves the unresolved comparison.

No clinical or physiological validation has been performed. Experimental fatigue thresholds and recovery rules do not constitute medical recommendations.

Final integration requires team review, documented approval of the proposed research design, consolidation of the individual report contributions and verification of the academic submission requirements.

Technical implementation completion does not imply academic submission readiness.

See [decisions](DECISIONS.md) and [progress](PROGRESS.md).
