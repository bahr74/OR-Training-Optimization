# Optimal Training Load and Fatigue Management Using Optimal Control Theory

A simple three-member Python research workspace for understanding and reproducing Yang and Lin (2025), then evaluating a team-approved improvement.

**Status: repository setup only.** No model, solver, experiments, or generated research results are implemented. Dependencies have not been installed. Work uses the existing repository root; Git was not initialized again, and nothing has been committed or pushed.

## Start here

1. Read [the university statement](references/OR%20Final%20Project.pdf), [project overview](docs/PROJECT_OVERVIEW.md), and [agent instructions](AGENTS.md).
2. Review [source provenance](references/SOURCES.md) and [workbook inventory](docs/DATA_INVENTORY.md).
3. Read your guide: [Member 1](docs/MEMBER_1.md), [Member 2](docs/MEMBER_2.md), or [Member 3](docs/MEMBER_3.md).
4. Review [proposed interfaces and integration](docs/INTEGRATION.md), [decisions](docs/DECISIONS.md), and [progress](docs/PROGRESS.md).

The statement requires individual work on a healthcare problem and approval of the reference before implementation. Topic eligibility, instructor approval, and the team-to-individual submission arrangement remain unconfirmed. The statement gives a deadline of **28 December 2026, week 11**. Do not start implementation until these prerequisites and the user's implementation authorization are recorded.

## Sources

Yang, Y., and Lin, C. (2025). *Feasibility of Using Optimal Control Theory and Training-Performance Model to Design Optimal Training Programs for Athletes*. Computer Modeling in Engineering & Sciences, 143(3), 2767-2783. [DOI](https://doi.org/10.32604/cmes.2025.064459).

Publisher originals are saved in `references/` and `data/raw/`. The supplementary workbook contains simulation outputs, not measured athlete data. See `references/SOURCES.md` for download URLs, integrity checks, and hashes.

## Layout

| Path | Purpose |
| --- | --- |
| `references/` | University statement, paper, supplementary document, original archive, provenance |
| `data/raw/`, `data/processed/` | Immutable publisher data; future derived data |
| `docs/` | Scope, member plans, inventory, provisional contracts, decisions and progress |
| `src/` | Four docstring-only modules and package marker |
| `notebooks/` | Future explanatory notebooks |
| `results/figures/`, `results/tables/` | Future verified experiment artifacts |
| `tests/` | Future meaningful model and solver checks |
| `report/` | Future mini research paper and individual contribution records |

The redundant nested `OR-Training-Optimization/` directory and its empty `.git/` directory were rechecked and removed with user approval using non-recursive deletion. They contained no unique files or valid Git repository/history. Use this repository root; no Git configuration was changed. The supplementary ZIP remains local and is excluded by its exact path in `.gitignore`; extracted originals and source provenance are intended for Git.

## Environment, later

`requirements.txt` lists only the requested stack, with no unverified version pins. After authorization, create an isolated virtual environment, install the requirements, and record the tested versions. No installation is needed to review this documentation. Modules currently do nothing; there is no application or experiment command yet. Future tests will run from the root using `python -m pytest` once implemented. No research tests have been run during setup.
