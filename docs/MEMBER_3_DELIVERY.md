

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

# Member 3 final technical delivery

**Date:** 2 December 2026
**Branch:** member-3-improvement
**Reviewed commit:** 2d65462
**Status:** Technical acceptance checks passed; ready for integration review.

## Completed contribution

Member 3 implemented the constrained SLSQP optimizer,
shared evaluation functions, numerical validation,
comparative experiments, sensitivity analysis, research
visualization and individual report contribution.

The original mathematical simulator and FBSM implementation
were reused without modification.

## Final verification

| Check | Recorded result |
| --- | --- |
| Full regression suite | 246 passed, 1 expected failure |
| Cross-solver validation | 24/24 passed |
| Comparative scenarios | 40/40 accepted |
| Matched comparisons | 36/36 available |
| Objective comparison failures | 0 |
| Nested objective checks | 22/22 passed |
| Trajectory records | 5160 |
| Research figures | 9 |
| Documentation links | 60 checked, none missing |
| Experiment code fingerprint mismatches | 0 |
| Changes to original sources relative to main | None |
| Changes to shared model and baseline relative to main | None |
| Dependency changes relative to main | None |

The final regression suite completed in 19.61 seconds
using the recorded local Python 3.13.3 environment.

The existing strict expected failure preserves the
documented publisher-source reproduction discrepancy.

## Git integration status

At the reviewed commit, member-3-improvement was
22 commits ahead of main and zero commits behind.

The shared base commit was 0138fc3.

The working tree was clean and synchronized with
the remote development branch.

Integration should preserve the individual commit history.

## Main findings

The constrained formulation satisfies the proposed
fatigue, recovery and daily load-change requirements
within the declared numerical tolerances.

The moderate combined configuration reduces maximum
fatigue by 27.27% and 23.56% for the two modeled athletes.

These reductions accompany terminal-performance decreases
of 30.43% and 31.05%, respectively.

The contribution is improved constraint representation
and quantitative trade-off analysis, not unconditional
performance or computational superiority.

## Delivery references

- [Member 3 technical handoff](MEMBER_3.md)
- [Individual research report](../report/member_3.md)
- [Primary results](../results/tables/member_3/primary_results.csv)
- [Experiment manifest](../results/tables/member_3/run_manifest.json)
- [Validation results](../results/tables/member_3/solver_validation.csv)
- [Research figures](../results/figures/member_3/)
- [Figure manifest](../results/figures/member_3/figure_manifest.json)
- [Project README](../README.md)

## Outstanding requirements

- Integration-lead and team review.
- Merge into main.
- Final academic manuscript preparation.
- Confirmation of instructor reference approval and
  healthcare-topic eligibility.
- Confirmation of individual/team submission arrangements.

The completed technical implementation does not establish
clinical effectiveness, injury prevention or medically
validated fatigue thresholds.
