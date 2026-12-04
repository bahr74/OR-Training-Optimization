
# Optimal Training Load and Fatigue Management Using Optimal Control Theory

A Python operations research project that investigates optimal training schedules using a fitness-fatigue mathematical model, Optimal Control Theory (OCT), and constrained numerical optimization.

The project reproduces the original optimization formulation of Yang and Lin (2025) and extends it with explicit accumulated-fatigue, recovery-day and daily training load-change constraints.

## Project status

All three individual technical contributions have been implemented and documented.

| Milestone | Recorded result |
| --- | --- |
| Supplementary data preparation | 21 sheets, 2709 simulated observations |
| Shared mathematical simulator | Implemented and independently verified |
| Original FBSM optimization | 8 original scenarios converged |
| Alternative SLSQP validation | 24/24 validation trials passed |
| Comparative experiments | 40/40 scenarios accepted |
| Matched comparisons | 36/36 available |
| Nested objective checks | 22/22 passed |
| Comparative trajectory records | 5160 |
| Member 3 research figures | 9 figures, PNG and SVG |
| Full regression suite | 255 passed, 1 expected failure |

The technical work is complete for exploratory evaluation and team integration review.

The individual report contributions are available. A consolidated academic submission, instructor reference approval, healthcare-topic eligibility and the individual/team assessment arrangement remain to be confirmed.

**Submission deadline:** 28 December 2026, week 11.

## Research objectives

1. Reproduce and verify the original fitness-fatigue mathematical model.
2. Implement the prescribed traditional training schedule.
3. Implement the original Forward-Backward Sweep Method (FBSM).
4. Develop an alternative optimizer using SciPy SLSQP.
5. Incorporate explicit fatigue and training-schedule constraints.
6. Compare original and constrained solutions under consistent numerical conditions.
7. Investigate performance-fatigue trade-offs through parameter sensitivity analysis.

## Mathematical model

The shared model describes the positive and negative effects of training load on modeled performance.

$$
\frac{df}{dt}=-\frac{f}{\tau_1}+k_1w
$$

$$
\frac{du}{dt}=-\frac{u}{\tau_2}+k_2w
$$

$$
p(t)=f(t)-u(t)
$$

The original optimization objective is:

$$
\max_w J=f(T)-u(T)-A\int_0^T w(t)^2\,dt
$$

subject to the original training load bounds.

The proposed constrained formulation additionally enforces:

- Maximum accumulated fatigue.
- Prescribed recovery-day load limits.
- Maximum changes in load between consecutive training days.

The original objective and shared model remain unchanged.

The optimization uses exact state propagation and left-held training controls on a 128-day horizon. There are 129 time nodes and 128 effective training intervals.

## Project architecture

```mermaid
flowchart TD
    A[Original research and supplementary data]
    A --> B[Shared fitness-fatigue simulator]
    B --> C[Traditional training]
    B --> D[Original FBSM optimization]
    B --> E[Constrained SLSQP optimization]
    C --> F[Shared evaluation metrics]
    D --> F
    E --> F
    F --> G[Comparative experiments]
    G --> H[Research tables and figures]
    H --> I[Research report]
```

## Team contributions

| Member | Responsibility | Main implementation | Report |
| --- | --- | --- | --- |
| Member 1 | Model, data and mathematical validation | `src/model.py`, `src/data_loader.py` | [Member 1](report/member_1.md) |
| Member 2 | Traditional baseline and original FBSM | `src/baseline.py` | [Member 2](report/member_2.md) |
| Member 3 | Constrained optimization and comparative evaluation | `src/improvement.py`, `src/evaluation.py` | [Member 3](report/member_3.md) |

## Primary experimental results

The moderate constrained configuration imposes a fatigue ceiling of 80% of the athlete-specific reference equilibrium, recovery every seventh day with a maximum load of 20%, and a maximum daily load change of 30 percentage points.

### Athlete 1

| Metric | Traditional | Original FBSM | Constrained SLSQP |
| --- | ---: | ---: | ---: |
| Final performance | 686.642 | 866.561 | 602.878 |
| Maximum fatigue | 1999.988 | 1998.048 | 1453.084 |
| Cumulative training load | 12485.000 | 8009.985 | 5933.964 |
| Training efficiency | 0.054997 | 0.108185 | 0.101598 |
| Objective value | 316.856 | 657.798 | 481.780 |
| Maximum daily change | 8.750 | 55.538 | 30.000 |

### Athlete 2

| Metric | Traditional | Original FBSM | Constrained SLSQP |
| --- | ---: | ---: | ---: |
| Final performance | 2055.261 | 2080.220 | 1434.366 |
| Maximum fatigue | 1000.000 | 1000.000 | 764.373 |
| Cumulative training load | 12485.000 | 10316.167 | 7501.557 |
| Training efficiency | 0.164618 | 0.201647 | 0.191209 |
| Objective value | 1685.476 | 1797.678 | 1271.164 |
| Maximum daily change | 8.750 | 77.088 | 30.000 |

Fitness, fatigue and performance use arbitrary model units. Cumulative training load uses percentage-point days.

Relative to original FBSM, the moderate constrained approach reduces maximum fatigue by approximately 27.27% for Athlete 1 and 23.56% for Athlete 2.

These reductions accompany terminal-performance decreases of approximately 30.43% and 31.05%, respectively.

All active constraints are satisfied within their declared numerical feasibility tolerances.

### Main findings

- SLSQP reproduces the original discrete analytical optimum within the selected numerical tolerances.
- FBSM is faster in seven of eight original-problem scenarios on the tested computer.
- Daily load-change constraints retain most original terminal performance but provide little peak-fatigue reduction.
- Prescribed recovery days reduce training exposure but can introduce abrupt load transitions.
- Combined restrictions substantially reduce modeled fatigue at meaningful performance costs.

The principal improvement is explicit constraint handling, not unconditional superiority in performance or computational speed.

## Research figures

### Athlete 1: training and state trajectories

![Athlete 1 trajectories](results/figures/member_3/athlete_1_trajectories.png)

### Athlete 2: training and state trajectories

![Athlete 2 trajectories](results/figures/member_3/athlete_2_trajectories.png)

### Performance-fatigue trade-offs

![Athlete 1 trade-offs](results/figures/member_3/athlete_1_performance_fatigue_tradeoff.png)

Additional sensitivity figures and the runtime comparison are available in [Member 3 figures](results/figures/member_3/).

## Repository structure

```text
OR-Training-Optimization/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── notebooks/
├── references/
├── report/
│   ├── member_1.md
│   ├── member_2.md
│   └── member_3.md
├── results/
│   ├── figures/
│   └── tables/
├── scripts/
│   ├── member_1_analysis.py
│   ├── member_2_analysis.py
│   ├── member_3_demo.py
│   ├── member_3_validation.py
│   ├── member_3_scenarios.py
│   ├── member_3_analysis.py
│   └── member_3_figures.py
├── src/
│   ├── model.py
│   ├── data_loader.py
│   ├── baseline.py
│   ├── improvement.py
│   └── evaluation.py
├── tests/
├── AGENTS.md
├── pytest.ini
├── requirements.txt
└── requirements-member1-lock.txt
```

## Installation

Run all commands from the repository root.

Member 3's recorded experiments used Python 3.13.3 with the existing dependency lock file. Members 1 and 2 recorded earlier runs using Python 3.12. Final integration and package replay used Python 3.12.10 with the same research lock; the instructions below use that verified final environment.

For a new Windows environment:

```powershell
py -3.12 -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements-member1-lock.txt

New-Item -ItemType Directory -Path .\tmp -Force
```

If a working environment already exists, activate it without recreating it.

The dependency lock records the tested research libraries. The broader `requirements.txt` retains the proposed project dependencies.

## Required original inputs

Before the full workflow, run `python -m scripts.prepare_sources --download-missing-archive`.
This verifies all five immutable inputs and retrieves the publisher ZIP if absent
from a clean clone. It never replaces existing sources or relaxes fingerprints.
The local submission package includes the original archive. See
[complete Windows reproduction instructions](docs/REPRODUCIBILITY.md), including
the separate document dependencies and Office requirements.

## Reproduce the experiments

```powershell
python -m scripts.member_1_analysis
python -m scripts.member_2_analysis

python -m scripts.member_3_validation
python -m scripts.member_3_scenarios
python -m scripts.member_3_analysis
python -m scripts.member_3_figures
```

These commands regenerate the derived research outputs. Measured runtimes, generation timestamps and associated fingerprints can differ between executions.

Original source files must remain unchanged.

For a standalone constrained optimization demonstration:

```powershell
python -m scripts.member_3_demo
```

## Automated testing

```powershell
python -m pytest
```

Recorded result:

```text
255 passed, 1 xfailed
```

The strict expected failure belongs to Member 1's documented publisher-source reproduction diagnostic.

It remains visible because the publisher's stored trajectories and the independently verified continuous mathematical model do not agree exactly under the tested conventions.

It is not a failed FBSM or SLSQP optimization test.

## Research evidence

| Artifact | Description |
| --- | --- |
| [Primary results](results/tables/member_3/primary_results.csv) | Main comparative research metrics |
| [Solver validation](results/tables/member_3/solver_validation.csv) | FBSM, SLSQP and analytical agreement |
| [Scenario catalog](results/tables/member_3/scenario_catalog.json) | Complete experimental configuration |
| [Comparative summary](results/tables/member_3/comparison_summary.csv) | All forty scenarios |
| [Trajectories](results/tables/member_3/comparison_trajectories.csv) | Training, fitness, fatigue and performance |
| [Constraint trade-offs](results/tables/member_3/constraint_tradeoffs.csv) | Matched comparative differences |
| [Constraint violations](results/tables/member_3/constraint_violations.csv) | Independent feasibility verification |
| [Nested objective checks](results/tables/member_3/nested_objective_checks.csv) | Mathematical consistency checks |
| [Run manifest](results/tables/member_3/run_manifest.json) | Settings, versions, source-code fingerprints and execution status |
| [Figure manifest](results/figures/member_3/figure_manifest.json) | Visualization reproducibility evidence |

## Documentation

- [Project overview](docs/PROJECT_OVERVIEW.md)
- [Mathematical model](docs/MODEL_MATHEMATICS.md)
- [Data inventory](docs/DATA_INVENTORY.md)
- [Numerical validation](docs/NUMERICAL_VALIDATION.md)
- [Integration contracts](docs/INTEGRATION.md)
- [Member 1 handoff](docs/MEMBER_1_HANDOFF.md)
- [Member 2 guide](docs/MEMBER_2.md)
- [Member 3 handoff](docs/MEMBER_3.md)
- [Project decisions](docs/DECISIONS.md)
- [Project progress](docs/PROGRESS.md)
- [Research source provenance](references/SOURCES.md)
- [Repository working instructions](AGENTS.md)

## Limitations

The supplementary workbook contains simulated trajectories, not observations from real athletes or patients.

The fitness-fatigue model uses simplified linear dynamics and fixed parameter sets.

The additional constraint thresholds are exploratory mathematical assumptions, not clinically validated safety limits.

The source workbook contains documented numerical and bookkeeping discrepancies. Exact source reproduction is not claimed.

The study demonstrates a potential fatigue-aware scheduling framework but does not establish injury prevention, clinical effectiveness or patient-specific exercise prescriptions.

## Main reference

Yang, Y., and Lin, C. (2025). Feasibility of Using Optimal Control Theory and Training-Performance Model to Design Optimal Training Programs for Athletes. *Computer Modeling in Engineering & Sciences*, 143(3), 2767-2783.

DOI: https://doi.org/10.32604/cmes.2025.064459

The original paper, supplementary documents and project statement are retained under `references/`, with the original supplementary workbook under `data/raw/`.

## Final academic deliverables

The consolidated research manuscript, formatted documents
and research presentation are available below.

| Deliverable | File |
| --- | --- |
| Consolidated research manuscript | [Markdown](report/final_paper.md) |
| Formatted research paper | [PDF](report/exports/Mini_Research_Paper.pdf) |
| Editable research paper | [Word](report/exports/Mini_Research_Paper.docx) |
| Research presentation | [PowerPoint](report/exports/Project_Presentation.pptx) |
| Presentation and oral-defense guide | [Defense notes](report/defense_notes.md) |
| Final submission requirements | [Submission documentation](docs/FINAL_SUBMISSION.md) |

The individual member reports remain preserved.

The experimental implementation and numerical validation
are technically complete. Academic approval and individual
submission requirements must be confirmed separately.

The proposed optimization constraints are exploratory
mathematical assumptions and are not clinically validated
training recommendations.
## Final integration correction and local package

The S25 diagnostic now receives the actual terminal horizon explicitly; production
model, FBSM and SLSQP implementations are unchanged. Final verification and the
before/after metrics are recorded in [final validation](docs/FINAL_VALIDATION.md).
`python -m scripts.build_submission_package` prepares the local handoff ZIP.
No bonus extension or external submission is included. Technical completion
does not resolve instructor/reference approval, healthcare eligibility, team
acceptance of exploratory thresholds, or permission for joint submission.
