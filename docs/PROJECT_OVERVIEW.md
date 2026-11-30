# Project overview

## Research question and scope

The project asks how training load can be scheduled to balance modeled fitness and fatigue and improve competition-day performance. The original methodology is Optimal Control Theory (OCT), with the Forward-Backward Sweep Method (FBSM) as its numerical optimization algorithm. Member 1 owns the shared mathematical model/data and integration, Member 2 the original baseline/FBSM, and Member 3 the eventual team-approved improvement/evaluation. No wearable, machine-learning or injury-prediction scope is included.

Member 1 implementation and exploratory experiments were explicitly authorized on 29 November 2026; Member 2's original baseline/FBSM work was separately authorized on 30 November 2026. Member 1 is technically complete and ready for handoff. Member 2's no-OCT schedule, discrete-consistent FBSM, tests, experiment artifacts and report contribution are implemented and pending integration review. Mathematical verification and local solver checks are distinct from source reproduction; documented differences are not hidden or claimed as exact agreement. Member 3's optimizer and final comparative optimization remain unimplemented and unauthorized. See the [Member 1 technical handoff](MEMBER_1_HANDOFF.md), [Member 2 guide](MEMBER_2.md), [report contributions](../report/), and [progress](PROGRESS.md).

## University requirements and unresolved eligibility

The university statement (`references/OR Final Project.pdf`, pp. 1-2) requires an individual mini research paper on a real healthcare operations problem, an approved 2025/2026 reference before implementation, a Python baseline, a meaningful individual contribution/comparison, discussion from OR and healthcare perspectives, source code and the main paper. Regular progress contributes to evaluation. Deadline: **28 December 2026, week 11**.

The selected paper is from 2025. Instructor approval of it, the sports-training topic's healthcare fit and permission for the proposed team/individual arrangement remain unconfirmed. The user authorized Member 1 and Member 2 exploratory technical work while retaining those gaps. This is not evidence of instructor approval or an academically approved submission. Member 3's individual contribution and the final meaningful improvement still require their own work, authorization and decisions.

## Source model and data

Yang and Lin (2025), DOI https://doi.org/10.32604/cmes.2025.064459, describe linear fitness/fatigue decay-and-response dynamics, performance as an offset plus fitness minus fatigue, bounded training load and a terminal reward with squared-load integral penalty. Source references, units, both athlete parameter sets and analytical control dependencies are verified in [the mathematical notes](MODEL_MATHEMATICS.md).

The official supplementary workbook has 21 sheets and 2,709 daily samples. It contains simulations, not real-athlete measurements. Some sheets lack state variables. The source-preserving processed data retains original values, missing fields and sheet/row provenance. Original file hashes remain unchanged; [the source record](../references/SOURCES.md) retains URLs and fingerprints.

## Current technical foundation

`src/model.py` implements pure exact propagation of the continuous model, with explicit left/right/linear controls, units, parameters and initial conditions. `src/data_loader.py` handles source parsing separately. `scripts/member_1_analysis.py` runs Member 1 audit and fixed-schedule experiments; `scripts/member_2_analysis.py` runs the no-OCT and FBSM baseline comparisons. The [shared contract](INTEGRATION.md) provides callable APIs and runnable examples.

Mathematical verification, source reproduction and clinical validation are different. Analytical zero/constant-load checks agree within approximately 9.1e-13 a.u. Member 2's eight daily FBSM scenarios converged and were checked against an independent exact discrete control, continuous Eq. (S25), source trajectories and published tables. Test and experiment evidence is recorded in the Member 2 manifest and report; no source or clinical validation claim is implied.

Source investigations reveal different apparent numerical conventions, traditional taper/state inconsistencies, positive-minimum cumulative-load bookkeeping differences, a Sheet 19/Table S2 performance mismatch and an isolated one-unit Sheet 20 identity error. These are preserved and quantified in [the data inventory](DATA_INVENTORY.md) and [numerical validation](NUMERICAL_VALIDATION.md). No relaxed tolerance establishes full source reproduction.

## Next dependencies

Member 2's baseline is implemented on the shared conventions and awaits integration review. Member 3 must obtain team confirmation of the actual improvement and solver before implementation, then agree common evaluation metrics and approved comparison differences. SLSQP, fatigue ceilings, recovery rules and load budgets remain candidates only. No final comparative optimization results exist.

The Member 1 and Member 2 report contributions record their technical work; the complete academic submission is not approved or finished. Source-reproduction limitations and academic prerequisites remain open in [the decision record](DECISIONS.md). Simulation results do not establish physiological fatigue validity, injury prevention or healthcare effectiveness. No Git staging, commits, pushes, merges or branch changes are authorized.
