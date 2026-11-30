# Optimal Training Load and Fatigue Management Using Optimal Control Theory

**Member 1 is technically complete and ready for team handoff.** The shared continuous simulator, 21-sheet data pipeline, validation and report contribution are finalized. Published-result reproduction has documented limitations; exact workbook agreement is not a technical-completion requirement under the user's finalization criteria. This is authorized exploratory technical work; instructor reference approval, healthcare-topic eligibility and the individual/team submission arrangement remain unconfirmed. Deadline: 28 December 2026, per the university statement.

The original methodology is Optimal Control Theory; the paper's numerical optimization algorithm is FBSM. Member 2's FBSM and Member 3's improved optimizer/evaluation remain unimplemented placeholders. Member 1 has not optimized any training schedule.

Start with [the handoff](docs/MEMBER_1_HANDOFF.md), [implemented API](docs/INTEGRATION.md), [model equations](docs/MODEL_MATHEMATICS.md), [data inventory](docs/DATA_INVENTORY.md), and [numerical validation](docs/NUMERICAL_VALIDATION.md). The [Member 1 report contribution](report/member_1.md) contains actual results, limitations and linked figures. [Decisions](docs/DECISIONS.md) and [progress](docs/PROGRESS.md) distinguish verified work from pending choices. Read [AGENTS.md](AGENTS.md) before changes.

## Run from the repository root

Primary experiments use a daily 0..128-day grid, zero original initial states, exact propagation and left-held interval loads for both optimizers. The terminal load is bookkeeping only; copy the preceding effective load.

The local environment already exists. No global Python package installation was used.

```powershell
.venv\Scripts\python -m scripts.member_1_analysis
.venv\Scripts\python -m pytest
```

For another machine, create `.venv` with Python 3.12 and install `requirements-member1-lock.txt` into it. This records the tested installed dependencies. The original `requirements.txt` is the broader proposed stack; Jupyter was not needed for this contribution. Tests use a repository-local scratch directory configured in `pytest.ini`.

Executed evidence: **21 sheets, 2,709 samples, 29 figures, 504 method/variable error records; 62 tests passed and 1 strict expected failure**. The expected failure exposes unresolved continuous-model/source agreement. Zero-load and constant-load experiments agree with independent analytical solutions within approximately 9.1e-13 a.u. Source SHA-256 hashes remain unchanged.

## Repository layout

| Path | Purpose |
| --- | --- |
| `references/`, `data/raw/` | Immutable original statement, paper, supplement and simulated workbook; [provenance](references/SOURCES.md) |
| `src/model.py`, `src/data_loader.py` | Pure continuous simulator; separate source reader |
| `src/baseline.py`, `src/improvement.py`, `src/evaluation.py` | Other members' unchanged placeholders |
| `scripts/member_1_analysis.py`, `tests/` | Reproducible audit/experiments and meaningful verification |
| `data/processed/member_1/` | Normalized source data with missing states and provenance retained |
| `results/figures/member_1/`, `results/tables/member_1/` | Executed simulations, comparisons, hashes, settings, versions and test evidence |
| `docs/`, `report/member_1.md` | Contracts, handoff, findings and individual contribution draft |
| `notebooks/` | Reserved; no notebook required for the executable analysis |

The workbook contains simulations, not athlete measurements. Traditional taper/state inconsistencies, an isolated performance identity error, source-table differences and OCT interpolation/indexing residuals are documented, never repaired silently. Neither simulation agreement nor model verification establishes physiological or clinical efficacy.

Shared example: `simulate(time, training_load, parameters, initial_state, numerical_settings)` returns the five trajectory arrays plus metadata. All inputs, units and control conventions are explicit; see the handoff for a complete runnable example. Members 2 and 3 can reuse this technical foundation after their authorization and contract review. The improvement and solver remain team decisions.

Work remains on `member-1-model`. No staging, commits, pushes, merges or branch switches were performed. Review [the delivery record](docs/MEMBER_1_DELIVERY.md) for changed files, tree, results and pending decisions.

Yang, Y., and Lin, C. (2025). *Feasibility of Using Optimal Control Theory and Training-Performance Model to Design Optimal Training Programs for Athletes*. Computer Modeling in Engineering & Sciences, 143(3), 2767-2783. [DOI](https://doi.org/10.32604/cmes.2025.064459).


Portable test evidence and publication checks: `.venv\Scripts\python -m scripts.member_1_checks`. Raw local logs remain under ignored `tmp/member_1_review/`; published evidence uses relative paths. To run only correctness/data checks, use `.venv\Scripts\python -m pytest -m "not source_reproduction"`. The full suite retains the strict expected reproduction failure.
