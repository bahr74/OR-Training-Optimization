# Member 1: Mathematical Modeling and Data

## Role and responsibilities

You own the shared model and data understanding and serve as integration lead. Verify source equations, parameters, assumptions and units; inspect the supplementary data; define the mathematical problem; later implement and validate the simulator. Write the problem, model and data sections and maintain individual contribution records.

## Required reading

Read `AGENTS.md`, `docs/PROJECT_OVERVIEW.md`, `docs/MEMBER_1.md`, `docs/INTEGRATION.md`, `docs/DATA_INVENTORY.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md`, `references/SOURCES.md`, and `references/OR Final Project.pdf`. Read the paper Sections 2.1-2.3, Eqs. (2)-(12), and supplementary Sections 1-2; inspect the original Word equations, not just extracted prose. Use supplementary Sections 3-4 for additional scenario context.

Before work, read the confirmed and pending decisions and your progress rows. After authorized decisions, completed tasks, checks, handoffs or blocker changes, update `docs/DECISIONS.md` and your entries in `docs/PROGRESS.md` as appropriate. Record evidence and dates; coordinate shared decisions with Member 1 and affected members. Setup completion does not imply model or solver validation. All inline file paths are relative to the repository root.

Original research reading: `references/Yang_Lin_2025.pdf` and `references/Supplementary material.docx`, with section/equation guidance above.

## Assigned files

Primary: `src/model.py`, this guide, future model/data tests, member-named notebooks and report sections. Maintain data documentation and future derived data in `data/processed/`. Coordinate changes to shared instructions, requirements, package marker, overview and integration contracts. Do not edit original workbook or documents.

## Inputs and outputs

Inputs: original sources, scenario definitions, explicit grid/load, parameters and initial states. Expected later outputs: source-to-equation and source-to-sheet mapping, reviewed parameter/units table, validated simulation function, documented derived data if needed, model tests and report text. No implementation is authorized now.

## Dependencies

Instructor eligibility/approval and user authorization precede implementation. Agree simulation and data contracts with Members 2 and 3 before they build solvers. Their algorithms depend on your model; coordinate contract changes with both.

## Implementation plan, after authorization

1. Record instructor paper approval, healthcare fit, individual contribution arrangement and authorization to implement.
2. Create a source-linked equation/parameter table, including signs, initial conditions, bounds and units. Resolve conceptual fatigue versus measured physiology.
3. Map each workbook sheet to scenario, figure/table, numerical range and metadata. Investigate day-zero entries, tiny bound deviations, no-OCT first-day values, the taper-end mismatch and continuous-vs-daily interpretation. Do not repair the original workbook.
4. Agree the provisional interfaces, array shapes, time convention, interpolation and numerical integration with the team. Propose a small data reader location only if needed.
5. Implement only the shared model and justified data preparation, keeping I/O separate from equations.
6. Validate independent known solutions and grid behavior. Document mismatches separately from source reproduction.
7. Hand off model contract, checks and limitations; write your report contribution and update integration notes.

## Validation requirements

Check invalid shapes, nonfinite inputs, time ordering and parameter domains. Check zero-load exponential decay, a constant-forcing reference, the performance identity and grid refinement. Check workbook cell mapping without modifying raw bytes. Distinguish model correctness from matching the publisher's numerical conventions.

## Acceptance criteria

Sources and prerequisites are recorded; equations and units are traceable; all shared decisions are explicit; a simple reusable simulator passes agreed meaningful checks; original files retain their hashes; source discrepancies are disclosed; Members 2 and 3 can consume the agreed output; your report sections and individual contribution record are ready for integration.

## Ready-to-copy implementation prompt

```text
Act as Member 1, Mathematical Modeling and Data, in the existing repository.
First read AGENTS.md, docs/PROJECT_OVERVIEW.md, docs/MEMBER_1.md,
docs/INTEGRATION.md, docs/DATA_INVENTORY.md, docs/DECISIONS.md,
docs/PROGRESS.md, references/SOURCES.md,
references/OR Final Project.pdf, references/Yang_Lin_2025.pdf and the relevant
sections and original equations of references/Supplementary material.docx.
Check that instructor/reference eligibility and approval, the individual-work
arrangement, and explicit user implementation authorization are recorded.
If a required prerequisite is missing, stop and report it. This prompt alone
does not grant authorization. Verify equations and data conventions first;
do not invent parameters, data, approvals or results. Coordinate provisional
contract decisions with the team before dependent coding. Implement only the
authorized shared model/data work in owned files, with meaningful validation.
Preserve source bytes and keep derived data separate. Do not implement either
optimizer, select an improvement, install packages, commit or push without
separate authorization. Update docs/DECISIONS.md after authorized decisions
and docs/PROGRESS.md after work, checks, handoffs or blocker changes.
Report files changed, checks, discrepancies and blockers.
```
