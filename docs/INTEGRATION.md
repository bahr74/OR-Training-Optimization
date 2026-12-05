# Shared model and integration contract

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

Bonus integration (4 December 2026): optional adapters in `src/bonus/` reuse
this unchanged core contract. Pure-performance LP and robust max-min objectives
are explicitly named; they are not silently substituted for the original J.
Rolling recovery days are translated to local remaining-interval indices while
the absolute competition date is retained. A bonus-only solver adds the missing
previous-actual-load boundary; no production solver interface was changed.
Surrogates support only the fixed 128-day, zero-state, 0..100-bound, weekly
recovery schema. Compare different bonus objectives with explicit tables, not
the core solver-equivalence comparison contract. See `docs/BONUS_GUIDE.md`.


Shared integration contract — final verification 4 December 2026 (primary API unchanged).

Member 1's mathematical simulator and data preparation, Member 2's traditional schedule and original FBSM, and Member 3's constrained SLSQP and comparative evaluation are implemented.

All methods reuse the same underlying fitness-fatigue model and primary numerical conventions.

The recorded full regression suite reports 255 passed tests and one strict expected failure. All 24 original-problem validation trials and all 40 comparative experiments passed their acceptance criteria.

The technical work is complete and has received final numerical integration verification for exploratory evaluation. Exact publisher-workbook reproduction is not claimed. Academic eligibility, instructor approval, team acceptance of the exploratory improvement and final submission arrangements remain separate and unconfirmed.

## Primary team experiment configuration

Use **exact propagation with left-held control on a daily grid**, `time=np.arange(129,dtype=float)` (0 through 128 days, 129 nodes and 128 effective intervals). Set initial fitness, fatigue and performance offset explicitly to zero for the original scenarios. Use `athlete_parameters("athlete_1")` or `athlete_parameters("athlete_2")`. Pass settings `{"method":"exact","control":"left","time_unit":"day","load_unit":"percent","state_unit":"arbitrary"}`.

`load[i]` applies on `[time[i],time[i+1])`; the final stored value has no state or objective integral effect. Copy the last effective load into that final bookkeeping node. In a new optimizer, `load[0]` is the first interval decision, not the workbook's zero placeholder. For primary experiments use the same grid, control representation, initial states, parameters and exact interval integrals in both optimizers. The one-day grid matches the source reporting resolution and is simple to audit; it is a finite approximation of the continuous control problem, not proof of grid-independent optimality. Member 2 implemented and ran grid refinement against the analytical continuous control; see `docs/MEMBER_2.md` and `report/member_2.md`. Member 3 uses these same numerical conditions in the matched comparisons.

Exact propagation avoids ODE truncation error for held controls. Left holding gives one explicit decision per interval and unambiguous effort integrals: `sum(h*load[:-1])` and `sum(h*load[:-1]**2)`. Both athlete sets share these semantics. Right hold remains useful for source daily-load diagnostics; linear interpolation remains useful for verification and deliberate sensitivity analysis. Neither is an alternative primary team convention by default.

**Mathematical verification** checks equations, analytical solutions and implementation behavior. **Published-result reproduction** compares with the publisher's simulated output under explicitly labeled conventions. **Physiological validation** requires real empirical evidence and has not been performed. The documented reproduction differences do not invalidate the independently verified continuous model.

## Implemented API

`src.model.simulate(time, training_load, parameters, initial_state, numerical_settings)` returns a plain dictionary and performs no file I/O, plotting or optimization.

| Argument | Contract |
| --- | --- |
| `time` | Real finite 1-D array, N >= 2, strictly increasing, days; nonuniform grids allowed. Dynamics start at the first supplied time. Source runs use 0..128 inclusive. Future original optimization uses 0 and T. |
| `training_load` | Real finite 1-D array of exactly N **nodal** values, percentage points, 0..100. Invalid values raise ValueError, never clip. Nominal scenario bounds inside 0..100 are checked by optimizers/evaluation, not inferred here. |
| `parameters` | Dictionary with exactly `tau1,tau2,k1,k2`, finite positive real scalar values. Time constants: days. Gains retain the source's normalized dimensionless numerical convention; see mathematics notes for dimensional caution. |
| `initial_state` | Exactly `fitness,fatigue,performance_offset`, finite real scalars. States can be nonzero, including negative modeled changes. Offset is an additive intercept. To prescribe initial performance p0, use `performance_offset=p0-fitness0+fatigue0`. Source cases use three zeros. |
| `numerical_settings` | Exactly `method='exact'`, `control='left'/'right'/'linear'`, `time_unit='day'`, `load_unit='percent'`, `state_unit='arbitrary'`. All fields required. No hidden defaults. |

The unit declarations validate the interface, not a caller's physical calibration; numerical values alone cannot identify a wrong unit conversion. Inputs are copied, not mutated. Finite-range overflow raises a clear error. Unknown dictionary fields and unsupported methods/units are rejected so misspellings cannot silently change behavior.

`athlete_parameters('athlete_1' or 'athlete_2')` returns a fresh dictionary: `(tau1,tau2,k1,k2)=(25,10,1,2)` or `(30,5,1,2)`.

The returned arrays `time,training_load,fitness,fatigue,performance` all have length N. Performance always equals `performance_offset+fitness-fatigue`. `metadata` contains copies of the parameter, initial-state and settings dictionaries and the internal-grid description. There are no adaptive/internal time steps: each output interval is propagated analytically. This schema is the shared trajectory schema; metadata is the only addition to the original five proposed arrays.

## Control and metric semantics

For interval `[time[i],time[i+1]]`, `left` applies `load[i]` and ignores the final node for propagation. `right` applies `load[i+1]` and ignores the first node. `linear` connects adjacent nodal values. Endpoint values at isolated discontinuities have no integral effect. No mode shifts the source data. Recommended optimizer setting is exact/left; explicit exact/right is used for primary workbook daily-load comparisons. A caller can request exact/linear for a deliberate linearly interpolated control. Both optimizers must share the same choice in any fair comparison.

If optimization uses left holds, there are N-1 effective interval controls; the final stored load is bookkeeping, not an independent meaningful variable. Member 2's implementation copies the last effective control into that terminal node. The daily-grid FBSM uses the discrete adjoint of the exact shared transition and checks its solution against both an independent exact discrete analytical control and supplementary Eq. (S25) sampled at interval midpoints. The source continuous adjoint equations remain identifiable; the discrete update is not a claim about the publisher's undocumented internal discretization. Any discrete adjoint/gradient check must match exact propagation. The numerical choices and refinement results are documented in the Member 2 guide and report. This implementation is pending integration review.

For constant holds, unsquared load is `sum(h*q)` and squared penalty integral is `sum(h*q*q)`, choosing q by the declared endpoint. For linear control, the exact interval formulas are `h*(q0+q1)/2` and `h*(q0*q0+q0*q1+q1*q1)/3`. Evaluation owns their implementation. Simulator settings no longer contain metric quadrature or feasibility tolerances; those are separate explicit evaluation settings, because they do not affect state propagation. Optimizer options are separate again.

Original objective: maximize terminal fitness minus terminal fatigue minus A times the squared-load integral. Original A is positive; use 0.0003 for main cases. Unsquared cumulative load and efficiency are reporting metrics, not this objective. For exactly zero cumulative load, efficiency is `None` with status `undefined_zero_load`, exported blank/null. A near-zero policy, if introduced, needs an explicit threshold and rationale. No threshold is presently selected.

## Data API

`src.data_loader.load_workbook_data(workbook_path)` returns `(dataframe, catalog)` without writing. `scenario_catalog()` supplies stable source-sheet/scenario mapping. The returned catalog additionally preserves original A1 descriptions, headers and units. `reference_scenario(dataframe, scenario_id)` selects a copy in original row order. `export_processed(dataframe,catalog,output_directory)` writes `reference_trajectories.csv` and `scenario_catalog.json` to the supplied derived location (use `data/processed/member_1/`). It rejects paths in raw/reference directories. `source_hashes(repository_root)` returns relative-path SHA-256 values.

Columns: `scenario_id,athlete_id,source_method,source_workbook,source_sheet,source_row,source_cells,time_days,training_load_pct,fitness,fatigue,performance`. Column order is not a caller contract; select by name. Missing source states remain NaN. A source row corresponds to Excel row 4+day. No imputation, clipping, unit rescaling or deduplication occurs. Formula-bearing trajectory cells are rejected because cached values are not adequate source evidence. The reader is deliberately specific to the known publisher layout, not a general spreadsheet importer.

```python
from src.data_loader import load_workbook_data, reference_scenario
data, catalog = load_workbook_data("data/raw/Supplementary data.xlsx")
reference = reference_scenario(data, "athlete_2_oct_lb20")
# These are published simulated states, not athlete measurements.
```

All 21 identifiers and figure/table mappings are in [the inventory](DATA_INVENTORY.md) and exported catalog. Distinct sheets keep distinct IDs even where arrays repeat. Source-specific diagnostic controls are confined to `scripts/member_1_analysis.py` and carry method labels such as `exact_linear_next`. They are not a replacement dataset.

## Runnable simulation example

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

Run from the root using the local environment: `.venv\Scripts\python -m scripts.member_1_analysis`, `.venv\Scripts\python -m scripts.member_2_analysis`, and `.venv\Scripts\python -m pytest`. On another machine, create a venv and install `requirements-member1-lock.txt` for the tested runtime. The original `requirements.txt` remains the broader proposed stack; Jupyter was not needed or installed. Source inspection used PyMuPDF 1.26.6, which is included in the environment lock but not imported by the research implementation.


## Implemented optimizer and evaluation contracts

### Public interfaces

```text
baseline.traditional_training_load(time)

baseline.solve_fbsm(
    time, parameters, initial_state,
    objective, bounds, numerical_settings, options
)

improvement.solve_improved(
    time, parameters, initial_state,
    objective, bounds, constraints,
    numerical_settings, options
)

evaluation.load_integrals(
    time, training_load, control
)

evaluation.summarize(
    trajectory, objective, bounds,
    numerical_settings, constraints=None
)

evaluation.compare(
    baseline_result, improved_result, comparison_plan
)
```

### Objective and bounds

The objective dictionary contains exactly:

```python
objective = {
    "A": 0.0003,
    "definition": (
        "terminal_fitness_minus_fatigue_minus_squared_load_integral"
    ),
}
```

The bounds dictionary contains exactly:

```python
bounds = {
    "lower": 0.0,
    "upper": 100.0,
}
```

Bounds are expressed in percentage points.

Some solver metadata additionally includes a bounds unit field. Extract only `lower` and `upper` when passing these bounds to the evaluation functions.

### FBSM options

```python
options = {
    "initial_control": 50.0,
    "relaxation": 0.5,
    "tolerance": 1e-6,
    "max_iterations": 500,
}
```

The original FBSM formulation enforces the original training load bounds. It does not enforce Member 3's additional constraints.

### SLSQP options

```python
options = {
    "initial_control": 50.0,
    "max_iterations": 1000,
    "ftol": 1e-11,
    "load_tolerance": 1e-6,
    "fatigue_tolerance": 1e-6,
}
```

The initial control may be a scalar or a vector containing one value per effective interval.

The improved solver uses exact left-held controls, analytical objective gradients and linear constraints.

### Additional constraints

An empty dictionary or `None` disables the additional constraints.

Example:

```python
constraints = {
    "max_fatigue": 1600.0,
    "recovery_days": list(range(7, 129, 7)),
    "recovery_max_load": 20.0,
    "max_daily_load_change": 30.0,
}
```

| Field | Meaning | Unit |
| --- | --- | --- |
| `max_fatigue` | Maximum modeled fatigue at every time node | a.u. |
| `recovery_days` | Prescribed effective intervals, numbered from 1 | Day indices |
| `recovery_max_load` | Maximum load on prescribed recovery days | Percentage points |
| `max_daily_load_change` | Maximum absolute consecutive daily load change | Percentage points |

Both recovery fields must be provided together.

Recovery and daily-change restrictions require held controls on a daily grid.

Conflicts between recovery load limits and the minimum training bound raise validation errors.

The fatigue ceiling includes the initial state and terminal state.

For exact held controls, state monotonicity inside each interval ensures that the node-based maximum is also the continuous fatigue maximum.

### Common result structure

```text
trajectory
objective_value
metrics
converged
status
iterations
diagnostics
metadata
```

The trajectory follows the shared simulator contract.

FBSM initially returns `metrics=None`; the experiment runner explicitly evaluates its available trajectory.

SLSQP returns independently evaluated metrics when a valid trajectory is available.

A prescribed traditional schedule uses `status="evaluated_prescribed"` and `converged=None` because it is not an optimization algorithm.

Optimization failures retain explicit status and any valid available final iterate. Unavailable metrics remain `None`.

SLSQP diagnostics distinguish numerical solver termination, independent feasibility, objective agreement, trajectory availability and execution time.

### Evaluation semantics

The evaluation module does not mutate supplied inputs.

It reports terminal states, peak fatigue, cumulative unsquared load, squared-load integral, training efficiency, the original objective and daily load changes.

Training efficiency is undefined for exactly zero cumulative load. No near-zero threshold has been introduced.

Inactive constraint violations are `None`. Active satisfied constraints have measured residuals of zero or small positive values within numerical tolerance.

Fatigue and load violations use different units and are not combined into a dimensionally inconsistent violation norm.

The experimental load feasibility tolerance is 1e-6 percentage points.

The experimental fatigue feasibility tolerance is 1e-6 arbitrary units.

### Matched comparison contract

```python
comparison_plan = {
    "kind": "constraint_change",
    "reference_constraints": {},
    "candidate_constraints": constraints,
    "load_tolerance": 1e-6,
    "fatigue_tolerance": 1e-6,
    "objective_tolerance": 1e-5,
}
```

Supported comparison types:

- `solver_only`: identical model and mathematical problem.
- `constraint_change`: original reference versus additional constraints.
- `schedule_comparison`: comparisons involving prescribed schedules or differing formulations.

The comparison function validates matching model parameters, initial states, time grids, numerical conventions, objectives and original bounds.

Only completed evaluated results that satisfy their native constraints are eligible for numerical comparison.

The original schedule is also evaluated against the candidate's additional restrictions to distinguish native feasibility from cross-evaluated violations.

Absolute changes use candidate minus reference.

Percentage changes are reported only for strictly positive reference values.

### Experiment interfaces

The scenario catalog defines 40 experimental configurations.

The comparative runner produces 40 summary records, 5160 trajectory records, 36 matched comparisons, 160 constraint-category records and 22 nested-objective checks.

Research outputs retain full numerical precision. The associated manifests record experiment settings, numerical versions, timing procedures and implementation fingerprints.

The visualization workflow consumes recorded results without rerunning optimization.


## Validation and known limits

See [equation provenance](MODEL_MATHEMATICS.md), [numerical validation](NUMERICAL_VALIDATION.md), [Member 2 results](MEMBER_2.md), [Member 3 results](MEMBER_3.md), and [project decisions](DECISIONS.md).

Member 1's mathematical simulator has independent analytical and numerical verification. Member 2's original daily FBSM scenarios converged and were compared with analytical and source-reported results.

Member 3's SLSQP reproduced the original discrete analytical optimum in all 24 validation trials. All 40 comparative experiments passed their numerical acceptance criteria.

The recorded regression suite reports 255 passed tests and one strict expected failure.

The expected failure exposes unresolved publisher-source reproduction differences. It must not be hidden by changing source data or weakening numerical tolerances.

Unresolved source discrepancies include traditional taper and state inconsistencies, residual OCT indexing/interpolation differences, positive-minimum cumulative-load totals, the Sheet 19/Table S2 terminal discrepancy and Sheet 20's one-unit performance identity error.

The additional constraints and numerical tolerances are implemented for exploratory experiments. They are not established clinical safety limits.

Instructor approval, healthcare eligibility, final team decisions and consolidated submission readiness remain unconfirmed.

Shared-contract changes must be coordinated with the integration lead and affected members. Original source files remain immutable. Git operations require explicit authorization.

The historical Member 1-only handoff gate was:

```powershell
python -m scripts.member_1_checks
```

That gate asserts the former `member-1-model` branch and unchanged future-member
files; it is not a final integration or submission-package check. Preserve it
as historical evidence. Use `docs/REPRODUCIBILITY.md` for the current complete
workflow and full regression suite, retaining the strict expected failure.

## Continuous-reference diagnostic contract

Supplementary S25 must receive the actual terminal horizon explicitly. Evaluation
points may be midpoints or subsets and must never determine the competition
time. The original horizon is 128 days. This diagnostic correction does not
change the simulator, discrete objective, FBSM or SLSQP interfaces.
