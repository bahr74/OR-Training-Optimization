# Member 3: Improvement and Evaluation

## Role and responsibilities

Propose a meaningful modification, then implement it only after team confirmation. Investigate fatigue, recovery and load constraints and consider SciPy SLSQP as one candidate. Compare original and improved approaches consistently, produce comparative artifacts and write improvement, evaluation and discussion sections.

## Required reading

Read `AGENTS.md`, `docs/PROJECT_OVERVIEW.md`, `docs/MEMBER_3.md`, `docs/INTEGRATION.md`, `docs/DATA_INVENTORY.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md`, `references/SOURCES.md`, and `references/OR Final Project.pdf`. Read the original paper's model, objective, results and limitations, and supplementary analytical/control and scenario sections in the original documents. Read Member 1's accepted model notes and Member 2's validated baseline handoff before experiments.

Before work, read the confirmed and pending decisions and your progress rows. After authorized decisions, completed tasks, checks, handoffs or blocker changes, update `docs/DECISIONS.md` and your entries in `docs/PROGRESS.md` as appropriate. Record evidence and dates; coordinate shared decisions with Member 1 and affected members. Setup completion does not imply model or solver validation. All inline file paths are relative to the repository root.

Original research reading: `references/Yang_Lin_2025.pdf` and `references/Supplementary material.docx`, with section/equation guidance above.

## Assigned files

Primary: `src/improvement.py`, `src/evaluation.py`, this guide, future improvement/evaluation tests, member-named notebooks, comparative results and report sections. Coordinate any changes to shared model or baseline with their owners.

## Inputs and outputs

Inputs: common simulator and data conventions, documented baseline, team-approved modification and solver, explicit constraint definitions and scenario settings. Later outputs: common-schema improved results, convergence and feasibility diagnostics, consistent metric/comparison functions, reproducible figures/tables and limitations discussion. No candidate constraint is a medically validated limit by default.

## Dependencies and decisions

Instructor prerequisites and user authorization come first. Member 1 supplies the shared model; Member 2 supplies an assessed baseline. Team confirmation must identify the actual mathematical change, its rationale, solver and comparison plan. Candidate ideas include a fatigue-state ceiling, a rolling load budget or prescribed recovery periods. These are proposals, not selected requirements; thresholds and units require justification. Switching to SLSQP alone may not establish a meaningful improvement.

## Implementation plan, after authorization

1. Confirm prerequisites and review shared model and baseline limitations.
2. Present a concise improvement proposal: source motivation, changed mathematical problem, constraint definitions, feasibility implications, candidate solver and comparison indicators. Obtain team confirmation before coding it.
3. Agree evaluation definitions and common scenarios with both members. Separate objective value from cumulative unsquared load, include training efficiency with explicit zero-load handling, and report constraint tradeoffs.
4. Implement the approved method using the shared simulator and result schema; make initialization, tolerances and solver failure visible.
5. Independently evaluate constraint violations and objective/metrics. Check inactive constraints against baseline where mathematically comparable.
6. Compare under matched parameters, horizon, initial states and numerical resolution. Identify any intentionally changed constraints or objectives; do not call a lower terminal performance a failure if an agreed tradeoff explains it.
7. Produce comparative artifacts, discussion of simulation-only evidence and individual contribution records.

## Validation requirements

Check constraint units, boundary cases, infeasibility, convergence and invalid comparisons. Compute feasibility independently of the optimizer's success flag. For runtime comparisons use the same environment and disclose timing procedure. Do not optimize against the reference trajectories and then present them as independent validation. Proposed numerical limits do not establish health outcomes.

## Acceptance criteria

Team decision and research contribution are explicit; implementation follows the approved change; both methods share the model; results expose convergence and feasibility; comparisons use common settings and documented metrics; tradeoffs and source limitations are explained; report sections and artifacts are reproducible. Failed or infeasible runs are retained as failures.

## Ready-to-copy implementation prompt

```text
Act as Member 3, Improvement and Evaluation, in the existing repository.
Read AGENTS.md, docs/PROJECT_OVERVIEW.md, docs/MEMBER_3.md,
docs/INTEGRATION.md, docs/DATA_INVENTORY.md, docs/DECISIONS.md,
docs/PROGRESS.md, references/SOURCES.md,
references/OR Final Project.pdf, references/Yang_Lin_2025.pdf, and relevant
sections/equations of references/Supplementary material.docx. Review Member 1's accepted simulator and Member 2's baseline
validation. Verify instructor approval/eligibility, individual-work arrangement,
explicit user implementation authorization, and recorded team confirmation of
the improvement and solver. If a prerequisite is missing, stop and report it;
this prompt is not authorization. Implement only the authorized improvement
and evaluation in owned files. SLSQP and additional constraints are candidates
until confirmed. Reuse the shared model, preserve source data, report solver
failure and independently verify feasibility. Compare with matched settings;
never invent results or claim clinical validation. Do not install packages,
commit or push without separate authorization. Report changes, checks,
tradeoffs, limitations and blockers. Update docs/DECISIONS.md after authorized
decisions and docs/PROGRESS.md after work, checks, handoffs or blocker changes.
```
