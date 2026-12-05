# Member 1 technical handoff

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

Final integration note, 4 December 2026: this is the historical 29 November
handoff. Its branch, authorization and future-member statements describe that
date. All three contributions are now implemented and numerically verified on
`final-review-bonus`; see `docs/FINAL_VALIDATION.md`. Academic approval and
team confirmation remain separate and unconfirmed.

29 November 2026. **Member 1 technically complete and ready for handoff.** Exact source reproduction remains limited and is not a technical-completion gate. Current branch: `member-1-model`. Instructor/reference approval, healthcare eligibility and individual/team assessment permission remain unconfirmed. Current authorization covers Member 1 exploratory technical work only.

## Primary team experiment configuration

Use **exact propagation with left-held control on a daily grid**, `time=np.arange(129,dtype=float)` (0 through 128 days, 129 nodes and 128 effective intervals). Set initial fitness, fatigue and performance offset explicitly to zero for the original scenarios. Use `athlete_parameters("athlete_1")` or `athlete_parameters("athlete_2")`. Pass settings `{"method":"exact","control":"left","time_unit":"day","load_unit":"percent","state_unit":"arbitrary"}`.

`load[i]` applies on `[time[i],time[i+1])`; the final stored value has no state or objective integral effect. Copy the last effective load into that final bookkeeping node. In a new optimizer, `load[0]` is the first interval decision, not the workbook's zero placeholder. For primary experiments use the same grid, control representation, initial states, parameters and exact interval integrals in both optimizers. The one-day grid matches the source reporting resolution and is simple to audit; it is a finite approximation of the continuous control problem, not proof of grid-independent optimality. Member 2 must assess optimizer/grid convergence against the analytical continuous control where applicable. Member 3 must use the same numerical conditions, except for explicitly approved experimental modifications.

Exact propagation avoids ODE truncation error for held controls. Left holding gives one explicit decision per interval and unambiguous effort integrals: `sum(h*load[:-1])` and `sum(h*load[:-1]**2)`. Both athlete sets share these semantics. Right hold remains useful for source daily-load diagnostics; linear interpolation remains useful for verification and deliberate sensitivity analysis. Neither is an alternative primary team convention by default.

**Mathematical verification** checks equations, analytical solutions and implementation behavior. **Published-result reproduction** compares with the publisher's simulated output under explicitly labeled conventions. **Physiological validation** requires real empirical evidence and has not been performed. The documented reproduction differences do not invalidate the independently verified continuous model.

## Use these files

- `src/model.py`: pure exact continuous simulator and published parameter dictionaries.
- `src/data_loader.py`: source-specific parser, stable scenario mapping and provenance-preserving exports.
- `docs/INTEGRATION.md`: implemented API v1; optimizer/evaluation APIs remain proposals.
- `docs/MODEL_MATHEMATICS.md`: verified equations, source references, analytical states and Member 2 control dependencies.
- `docs/DATA_INVENTORY.md`: complete 21-sheet audit and source issues.
- `docs/NUMERICAL_VALIDATION.md`: 12-method investigation, metrics and tolerances.
- `report/member_1.md`: finalized source-grounded Member 1 report contribution.

Time is days; load uses 0-100 percentage points; states use arbitrary units. Exact left-held loads are recommended for both future optimizers. Right hold and linear interpolation are explicit supported alternatives. Source comparison uses right hold, with additional explicitly shifted and discrete diagnostic hypotheses. Never mix those hypotheses into the common continuous-model comparison without a recorded change.

```python
import numpy as np
from src.model import athlete_parameters, simulate

time = np.arange(129, dtype=float)  # days 0 through 128
load = np.full(129, 50.0)          # percentage points, not fractions
parameters = athlete_parameters("athlete_1")
initial = {"fitness": 0.0, "fatigue": 0.0, "performance_offset": 0.0}
settings = {"method": "exact", "control": "left", "time_unit": "day",
            "load_unit": "percent", "state_unit": "arbitrary"}
trajectory = simulate(time, load, parameters, initial, settings)
print(trajectory["performance"][-1])  # about 242.532732
```

Read source data with `load_workbook_data(...)` and `reference_scenario(...)`. For example `athlete_1_oct_lb0` is Sheet 2, `athlete_2_traditional` Sheet 13, `athlete_2_oct_lb20` Sheet 15. Partial sheets retain missing fitness/fatigue. Complete mapping is in the processed catalog.

```python
from src.data_loader import load_workbook_data, reference_scenario
data, catalog = load_workbook_data("data/raw/Supplementary data.xlsx")
reference = reference_scenario(data, "athlete_1_oct_lb0")
scenario_ids = [scenario["scenario_id"] for scenario in catalog]
print(scenario_ids)  # all 21 stable source-sheet identifiers
```

## Executed evidence

- 21 sheets, 2,709 samples, 29 PNG figures, 504 candidate/variable error records.
- 62 automated passes; 1 strict expected failure for unresolved continuous-source reproduction; no ordinary failures/errors or skips.
- Constant/zero-load analytical checks agree within 9.1e-13 a.u.; tests allow 1e-9 for roundoff.
- Extra no-OCT state trajectories match a discrete impulse model below 8e-12 a.u., but that model is not the shared continuous simulator.
- Shifted linear forcing greatly reduces OCT mismatch but does not exactly reproduce it. No loose reproduction tolerance is accepted.
- All original fingerprints remain unchanged; settings and versions are in `results/tables/member_1/run_manifest.json`.

Regenerate with `.venv\Scripts\python -m scripts.member_1_analysis`; test with `.venv\Scripts\python -m pytest`. The environment lock records what actually ran. No notebook/Jupyter is required.

## Member 2 dependencies

Review Eqs. (9)-(12), (S22)-(S25). Derive a discrete adjoint/control gradient consistent with exact propagation and chosen control representation. With left holds, only N-1 controls affect states; define the terminal bookkeeping value. Document bounds, objective quadrature, iterate norm, relaxation, iteration limit and failure handling. No FBSM was implemented here. Full source reproduction remains unresolved; analytical mathematical agreement and workbook agreement are different checks.

## Member 3 dependencies

Agree evaluation settings and metrics with Member 2. Use exact interval integrals for the declared control, and preserve undefined zero-load efficiency. Obtain team confirmation of the mathematical improvement, constraints, units/limits, solver and fair comparison plan. No improved optimizer, evaluation module or comparative optimization experiment was implemented here.

## Continuation prompt: Member 2

```text
Act as Member 2 in this existing repository. This continuation prompt is a handoff,
not new implementation authorization. Read AGENTS.md, docs/DECISIONS.md,
docs/PROGRESS.md, docs/MEMBER_2.md, docs/MEMBER_1_HANDOFF.md,
docs/INTEGRATION.md, docs/MODEL_MATHEMATICS.md, docs/NUMERICAL_VALIDATION.md,
the university statement, original paper and native supplementary equations.
Verify the user's separate Member 2 authorization and academic approval status;
record any explicitly authorized exploratory exception without inventing approval.
When authorized, implement only the original baseline/FBSM responsibilities.
Member 1 is technically complete; quantified workbook differences do not block
optimizer work. Keep mathematical optimizer validation independent of exact
workbook reproduction.
Reuse src.model.simulate and the stable data API. Keep exact continuous dynamics
separate from discrete/shifted source diagnostics. Use explicit shared grid,
control semantics and exact interval objective integrals. Handle the unused final
node for left-held control and derive a consistent discrete adjoint. Implement the original FBSM and independently validate the optimizer against
the continuous analytical control S22-S25, with grid/refinement evidence. Report convergence,
feasibility and source discrepancies honestly. Do not fit away inconsistencies,
edit originals, implement Member 3's optimizer, stage, commit, push, merge or
switch branches. Coordinate contract changes with the lead and Member 3.
Update your decisions/progress, tests, results and individual report contribution.
```

## Continuation prompt: Member 3

```text
Act as Member 3 in this existing repository. This handoff does not authorize
implementation or select an improvement. Read AGENTS.md, docs/DECISIONS.md,
docs/PROGRESS.md, docs/MEMBER_3.md, docs/MEMBER_1_HANDOFF.md,
docs/INTEGRATION.md, docs/MODEL_MATHEMATICS.md, docs/NUMERICAL_VALIDATION.md,
the sources and Member 2's eventual baseline evidence. Verify separate user
authorization and team confirmation of the improvement/constraints/solver,
and accurately record unresolved academic prerequisites. Reuse the shared
continuous simulator without duplicating its equations. Agree common grid,
control semantics, evaluation settings and exact interval load integrals with
Member 2. Return undefined zero-load efficiency explicitly. Preserve failure,
convergence and feasibility evidence. Compare approved scenarios consistently,
and do not treat different native objectives as direct improvement evidence.
SLSQP, fatigue limits, recovery rules and load budgets remain candidates.
Do not edit raw sources or stage, commit, push, merge or switch branches.
Update owned tests, results, report contribution, decisions and progress.
```

## Pending human/research decisions

Instructor/reference approval, sports-training healthcare fit and individual assessment arrangement require evidence. Member 2 and Member 3 implementation require their own authorization. The improvement and final comparison need team confirmation. Exact publisher numerics cannot be established from this workbook alone; traditional states are internally incompatible with a single forcing sequence in the final days. The user explicitly accepted quantified reproduction limitations in the finalization request. These remain scientific limitations, not unresolved Member 1 correctness requirements. Member 2 has the technical foundation to begin FBSM after authorization; Member 3 can begin authorized work once its improvement/solver are approved, with final comparisons dependent on the baseline.


Historical Member 1-only handoff gate (asserts the former member-1-model branch; use docs/REPRODUCIBILITY.md for current final integration checks): `.venv\Scripts\python -m scripts.member_1_checks`. Raw local logs remain under ignored `tmp/member_1_review/`; published evidence uses relative paths. To run only correctness/data checks, use `.venv\Scripts\python -m pytest -m "not source_reproduction"`. The full suite retains the strict expected reproduction failure.
