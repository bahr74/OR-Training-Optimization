# Member 2: Original Algorithm and Baseline

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

## Current status

The user authorized exploratory Member 2 technical work on 30 November 2026. The no-OCT schedule, discrete-consistent FBSM, focused tests, experiment workflow and report contribution are implemented. This authorization is not instructor approval: reference approval, sports-training healthcare eligibility and the individual/team arrangement remain unconfirmed. See [the report contribution](../report/member_2.md), [the run manifest](../results/tables/member_2/run_manifest.json), and the Member 2 artifacts under `results/`.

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

Exploratory technical implementation was explicitly authorized by the user; instructor approval, healthcare fit and the individual/team arrangement remain unresolved and must not be represented as approved. Member 1's shared model and numerical contract are implemented and used directly. The FBSM and no-OCT schedule do not duplicate the simulator or alter conventions to match tables. Member 3's improvement and final comparative optimization remain outside this authorization.

## Implementation plan and completed work

1. Reviewed the accepted equations, workbook mapping and shared model contracts. Academic prerequisites remain unresolved, so this is exploratory technical work only.
2. Used the shared 0..128-day grid, 128 left-held interval controls, exact state propagation and interval integrals. Implemented an explicit discrete adjoint, projected FBSM update, relaxation 0.5, absolute tolerance \(10^{-6}\), maximum 500 iterations, and explicit nonconvergence status.
3. Implemented the paper's no-OCT schedule separately from optimization.
4. Compared all eight FBSM scenarios against the exact discrete analytical control, continuous Eq. (S25), source trajectories and published tables. Ran grid refinement at 1, 0.5, 0.25 and 0.125 day steps. Source discrepancies remain reported rather than forced to match.
5. Added reproducible tables, figures, run settings and source fingerprints in `results/tables/member_2/` and `results/figures/member_2/`, with the runnable workflow `scripts/member_2_analysis.py`.
6. Added the Member 2 report contribution and focused tests. After the final documentation updates, the analysis workflow completed successfully and the full suite reported 76 passed and one existing strict expected failure.
7. Baseline is ready for integration review and Member 3 handoff. This does not authorize or implement Member 3's optimizer or a final comparative optimization.

## Validation requirements

Check original state/adjoint boundary conditions, control feasibility, objective consistency and convergence residuals. Test nonconvergence and invalid inputs. Compare analytical and FBSM controls, source trajectories and grid refinement. Separate continuous mathematical agreement from discrete spreadsheet agreement; disclose day-zero and bound-rounding issues. Never claim source reproduction from plots alone.

## Acceptance criteria

The original method remains identifiable; implemented scenarios use Member 1's simulator; numerical choices are documented; analytical and source comparisons include errors; convergence/failure cases are reported; reproduction mismatches remain visible; relevant figures/tables and the baseline report contribution are reproducible and ready for integration.

## Ready-to-copy implementation prompt

```text
Act as Member 2, Original Algorithm and Baseline, in the existing repository.
Read AGENTS.md, docs/PROJECT_OVERVIEW.md, docs/MEMBER_2.md,
docs/INTEGRATION.md, docs/DATA_INVENTORY.md, docs/DECISIONS.md,
docs/PROGRESS.md, references/SOURCES.md,
references/OR Final Project.pdf, references/Yang_Lin_2025.pdf, and relevant
sections of references/Supplementary material.docx including native Word
equations for the analytical control.
The user explicitly authorized exploratory Member 2 technical implementation
on 30 November 2026; this is not instructor approval or academic clearance.
Reuse the accepted shared model and preserve raw sources. The original no-OCT
schedule, bounded discrete-consistent FBSM, tests, experiment outputs and report
contribution are implemented. Verify the run and tests, report source
discrepancies, and hand off the baseline. Do not implement Member 3's
improvement or final comparative optimization, claim academic approval, alter
the shared contract without coordination, or commit/push/switch branches
without separate authorization. Update Member 2's progress and decision
records with verified evidence.
```
