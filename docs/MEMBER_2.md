# Member 2: Original Algorithm and Baseline

## Role and responsibilities

Understand and reproduce the published FBSM method and original scenarios in Python. Validate against the supplementary trajectories, published tables and analytical optimal-control expression. Reproduce relevant figures and write baseline, numerical-method and validation sections. Keep the no-OCT comparator distinct from the FBSM baseline.

## Required reading

Read `AGENTS.md`, `docs/PROJECT_OVERVIEW.md`, `docs/MEMBER_2.md`, `docs/INTEGRATION.md`, `docs/DATA_INVENTORY.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md`, `references/SOURCES.md`, and `references/OR Final Project.pdf`. Read paper Section 2.2, Eqs. (9)-(12), Section 2.3 and relevant results; read supplementary Section 2, especially Eqs. (S22)-(S25), in the original DOCX math. Review alternate scenarios in Sections 3-4.

Before work, read the confirmed and pending decisions and your progress rows. After authorized decisions, completed tasks, checks, handoffs or blocker changes, update `docs/DECISIONS.md` and your entries in `docs/PROGRESS.md` as appropriate. Record evidence and dates; coordinate shared decisions with Member 1 and affected members. Setup completion does not imply model or solver validation. All inline file paths are relative to the repository root.

Original research reading: `references/Yang_Lin_2025.pdf` and `references/Supplementary material.docx`, with section/equation guidance above.

## Assigned files

Primary: `src/baseline.py`, this guide, future baseline tests, member-named notebooks, original-scenario figures/tables and report sections. Do not change `src/model.py` without Member 1 coordination or edit `src/improvement.py` / `src/evaluation.py` owned by Member 3.

## Inputs and outputs

Inputs: accepted Member 1 simulator and data mapping, explicit parameters, conditions, bounds, objective and numerical settings. Later outputs: no-OCT reference program, FBSM result using the shared schema, convergence diagnostics, source-comparison tables and original-scenario figures. Source-reported and reproduced values must be labeled separately.

## Dependencies

Implementation authorization and instructor prerequisites are mandatory. Member 1 must provide the reviewed shared model and contracts. Agree evaluation needs with Member 3; do not duplicate the simulator or silently alter conventions to match tables.

## Implementation plan, after authorization

1. Confirm prerequisites, then review accepted equations, workbook mapping and interfaces with Member 1.
2. List original scenarios and exact source settings. Resolve grid/day indexing, integration, FBSM updates, projection, convergence norm and any undocumented numerical details explicitly.
3. Reproduce the no-OCT program separately using the shared model.
4. Implement FBSM with explicit options, bounded controls, finite iteration limit and visible failure status. Avoid assuming supplementary daily outputs reveal every internal solver step.
5. Check analytical control from supplementary Eq. (S25) independently of the sweep implementation.
6. Compare trajectories, terminal performance, cumulative load, training efficiency and relevant paper tables/figures using declared tolerances. Investigate discrepancies before expanding to supplementary scenarios.
7. Hand off the baseline and run settings to Member 3; write validation discussion and individual contribution evidence.

## Validation requirements

Check original state/adjoint boundary conditions, control feasibility, objective consistency and convergence residuals. Test nonconvergence and invalid inputs. Compare analytical and FBSM controls, source trajectories and grid refinement. Separate continuous mathematical agreement from discrete spreadsheet agreement; disclose day-zero and bound-rounding issues. Never claim source reproduction from plots alone.

## Acceptance criteria

The original method remains identifiable; approved scenarios use Member 1's simulator; numerical choices are documented; analytic and source comparisons include errors and tolerances; convergence/failure cases are reported; reproduction mismatches remain visible; relevant figures/tables and baseline report sections are reproducible and ready for integration.

## Ready-to-copy implementation prompt

```text
Act as Member 2, Original Algorithm and Baseline, in the existing repository.
Read AGENTS.md, docs/PROJECT_OVERVIEW.md, docs/MEMBER_2.md,
docs/INTEGRATION.md, docs/DATA_INVENTORY.md, docs/DECISIONS.md,
docs/PROGRESS.md, references/SOURCES.md,
references/OR Final Project.pdf, references/Yang_Lin_2025.pdf, and relevant
sections of references/Supplementary material.docx including native Word
equations for the analytical control.
Verify recorded instructor approval/eligibility, the individual-work arrangement,
explicit user implementation authorization, and Member 1's accepted model/data
contract. If a prerequisite is missing, stop and report it; this prompt is not
authorization. Implement only authorized original-scenario and FBSM work in
owned files. Reuse the shared model and preserve raw sources. Validate against
the analytical expression and workbook with justified tolerances; report
convergence, failures and discrepancies. Do not implement the improvement,
invent missing numerical details or results, install packages, commit or push
without separate authorization. Summarize changes, checks and blockers. Update docs/DECISIONS.md after authorized decisions
and docs/PROGRESS.md after work, checks, handoffs or blocker changes.
```
