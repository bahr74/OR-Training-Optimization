# Project instructions

## Context and current boundary

Optimal Training Load and Fatigue Management Using Optimal Control Theory is an undergraduate Python research project based on Yang and Lin (2025), DOI: https://doi.org/10.32604/cmes.2025.064459.

On 29 November 2026, the user explicitly authorized Member 1's technical implementation, local environment/dependency preparation, fixed-schedule experiments, tests, report draft and shared-contract updates. On 30 November 2026, the user separately authorized Member 2's exploratory no-OCT baseline/FBSM implementation, environment use, tests, analysis artifacts and report contribution. Member 1's work is finalized for handoff; Member 2's baseline is implemented and documented, pending integration review. Exact workbook reproduction is not mandatory for the technical handoff when mathematical correctness is verified and discrepancies are documented. These authorizations do not constitute academic approval and do not authorize Member 3's improved optimizer or final comparative optimization. Do not initialize Git, create another root, stage, commit, push, merge or switch branches without explicit authorization. The required active branch for this work is `member-1-model`; if the current branch differs, report the discrepancy and coordinate rather than switching without authorization.

Read `references/OR Final Project.pdf` first. It requires an individual healthcare mini research paper, a 2025/2026 reference approved before implementation, a baseline, a meaningful individual improvement, comparison, code, and the main reference. Deadline: 28 December 2026 (week 11). Instructor approval, the sports-training topic's healthcare fit, and permission for the proposed team arrangement are unconfirmed. Do not represent them as approved. The user explicitly authorized exploratory Member 1 and Member 2 technical work while retaining these unresolved academic prerequisites; this is not an approved academic submission or a waiver from the instructor.

## Read before coding

Read this file, `docs/PROJECT_OVERVIEW.md`, your member guide, `docs/INTEGRATION.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md`, the original paper, and the relevant supplementary sections. All inline file paths in shared documentation are relative to the repository root; Markdown links resolve from their containing document. Use `references/SOURCES.md` for provenance and `docs/DATA_INVENTORY.md` for the initial workbook inspection. Read equations in the source document, including native Word math (OMML); extraction limited to ordinary Word text omits equations, and flattening math text loses fraction/exponent structure. Record source equation/section numbers before translating equations into code.

Never fabricate data, equations, parameters, approvals, or experimental results. Distinguish source-reported results, locally reproduced results, proposed methods, and unresolved details. The workbook contains simulation outputs, not observations from real athletes. Do not infer clinical efficacy, injury prevention, or physiological fatigue validation from simulations.

## Ownership

| Area | Owner |
| --- | --- |
| `src/model.py`, data inventory and future data preparation, `docs/MEMBER_1.md` | Member 1 |
| `src/baseline.py`, `docs/MEMBER_2.md` | Member 2 |
| `src/improvement.py`, `src/evaluation.py`, `docs/MEMBER_3.md` | Member 3 |
| `AGENTS.md`, README, dependencies, `src/__init__.py`, overview, integration contracts, `docs/DECISIONS.md`, `docs/PROGRESS.md`, source records | Member 1 as integration lead; coordinate changes with affected members |
| `tests/`, `notebooks/`, `results/`, `report/` | Each member owns their named artifacts; integration lead coordinates combined outputs |
| Original files in `references/` and `data/raw/` | Immutable source evidence |

Before changing another member's files or a shared contract, describe the reason and affected callers to the integration lead and obtain agreement. Implement modules through the shared model rather than duplicating equations. Do not silently change signatures, units, grids, objectives, or scenario identifiers. Add report contribution records for each member; repository roles alone do not satisfy individual assessment.

## Coding conventions

Use simple functions, NumPy arrays, and plain dictionaries. Use snake_case, explicit units in documentation, short docstrings, and clear validation errors. Avoid frameworks, databases, Docker, unnecessary classes, and hidden global configuration. Run commands from this repository root; use `from src.model import ...` when appropriate. Keep reusable logic in `src/`, notebooks for explanation, and outputs out of raw data. Use paths relative to the repository or explicit function inputs, never personal absolute paths in research code.

Use NumPy, SciPy, Pandas, Matplotlib, OpenPyXL, Jupyter, and Pytest as needed. The Member 1 local environment installs only necessary packages; Jupyter was not needed. Actual tested versions are recorded in `requirements-member1-lock.txt` and `results/tables/member_1/run_manifest.json`. Test mathematical behavior, reference agreement, constraints, and failure cases rather than placeholder implementation details.

Keep original OCT/FBSM behavior separate from proposed improvements. Additional fatigue/recovery/load constraints and SLSQP are candidates only; team confirmation is required before implementing them. No WHOOP, wearable integration, machine learning, or unrelated graduation-project scope.

## Evidence and handoff

Before work, read the decision and progress records. When an authorized decision is made or changes, update `docs/DECISIONS.md` with status, rationale, source/evidence, owner and date; never promote a proposal to confirmed without evidence. Coordinate shared-contract decisions with the integration lead and affected members. Update your milestone rows in `docs/PROGRESS.md` after completed work, validation, handoffs or blocker changes. Record actual checks and evidence, distinguish setup checks from research validation, and do not mark implementation complete during setup. Member 1 maintains shared setup and integration entries.

Preserve original filenames and bytes for supplementary assets. Write derived data only to `data/processed/`. Log source locations, scenario settings, numerical conventions, tolerances, convergence status, and discrepancies. Never claim a failed solver converged. Before handoff, report changed files, checks run, source comparisons, limitations, and pending decisions. Do not commit or push without explicit authorization.
