# Project instructions

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

## Context and current boundary

### Authorized bonus work — 4 December 2026

The owner explicitly authorized multi-objective epsilon-constraint optimization,
finite-scenario robust optimization, rolling-horizon adaptation, synthetic-data
Ridge/MLP optimizer surrogates and one simple Streamlit dashboard. Implement on
`final-review-bonus`, preserving validated core commit `3f73f60` and checkpoint
`v1.0-core`. The annotated tag was peeled and verified to resolve to the same
commit as HEAD (`3f73f602d314c727fb08a0e3d6dac28b8ee071da`).

Keep bonus code and generated evidence separate. Preserve all five production
modules, core results, original inputs, exported manuscript/presentation and the
untracked `submission/Final_Submission.zip`. The final-delivery brief now authorizes
updating paper/presentation exports and creating new final/review packages, while
preserving that core ZIP, source modules and scientific evidence. No real WHOOP/wearable integration or unrelated scope is authorized. No
staging, commits, pushes, merges, branch switches or external submission.
The earlier scope restrictions below describe the core-development period and
are superseded only for these explicitly authorized bonus extensions. Team 4/reference/OCT academic approval is owner-confirmed. Experimental policies
remain hypothetical; physiological validation is unestablished.


The repository is an undergraduate Python operations research project titled Optimal Training Load and Fatigue Management Using Optimal Control Theory, based on Yang and Lin (2025), DOI: https://doi.org/10.32604/cmes.2025.064459.

The user authorized Member 1's exploratory technical implementation on 29 November 2026, Member 2's original baseline/FBSM work on 30 November 2026, and Member 3's constrained SLSQP and comparative experimental work on 2 December 2026.

All three individual technical contributions are implemented, tested and documented. Member 3's implementation includes additional fatigue, recovery and daily load-change restrictions, comparative experiments, research figures and an individual report.

Development takes place in the existing repository. Member 3's integration work is performed on `member-3-improvement` until an explicitly authorized merge into `main`.

Verify the active branch and working-tree status before making changes. Do not initialize another repository, create another project root, switch branches, stage, commit, push or merge without explicit authorization for the relevant work.

Read `references/OR Final Project.pdf` before academic finalization. The statement requires an individual healthcare mini research paper, an approved 2025/2026 reference before implementation, a baseline, a meaningful individual improvement, comparison, Python code and the main reference.

Deadline: 28 December 2026, week 11.

Team 4, the Yang–Lin reference and OCT/Python–SciPy methodology are instructor-approved according to the owner-supplied final-delivery brief. Individual contributions must remain explicit. Experimental fatigue/recovery/ramp thresholds are hypothetical; this approval is not clinical validation.

Mathematical correctness, numerical validation, exact publisher-source reproduction and clinical effectiveness are separate claims. Do not treat one as proof of another.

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

Use NumPy, SciPy, Pandas, Matplotlib, OpenPyXL, Jupyter, and Pytest as needed. 
The dependency lock is retained under `requirements-member1-lock.txt`. Member 3 successfully executed the integrated regression suite and comparative experiments using Python 3.13.3 with the existing locked dependencies. Earlier Member 1 and Member 2 runs used Python 3.12. Actual environment versions are recorded in the corresponding run manifests.



Keep original OCT/FBSM behavior separate from the implemented exploratory SLSQP formulation. Preserve the original model, objective, baseline behavior and numerical conventions.

The implemented additional constraints are fatigue ceilings, prescribed recovery-day loads and maximum daily training load changes. Their experimental thresholds and final research use remain subject to team confirmation.

Do not add new constraints, change shared contracts or expand research scope without coordination and authorization.

No WHOOP, wearable integration, machine learning or unrelated graduation-project scope.

## Evidence and handoff

Before work, read the decision and progress records. When an authorized decision is made or changes, update `docs/DECISIONS.md` with status, rationale, source/evidence, owner and date; never promote a proposal to confirmed without evidence. Coordinate shared-contract decisions with the integration lead and affected members. Update your milestone rows in `docs/PROGRESS.md` after completed work, validation, handoffs or blocker changes. Record actual checks and evidence, distinguish setup checks from research validation, and do not mark implementation complete during setup. Member 1 maintains shared setup and integration entries.

Preserve original filenames and bytes for supplementary assets. Write derived data only to `data/processed/`. Log source locations, scenario settings, numerical conventions, tolerances, convergence status, and discrepancies. Never claim a failed solver converged. Before handoff, report changed files, checks run, source comparisons, limitations, and pending decisions. Do not commit or push without explicit authorization.
