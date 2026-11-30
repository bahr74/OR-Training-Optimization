# Shared model and integration contract

Member 1 technical API v1 and Member 2 baseline integration, 30 November 2026. The integration lead explicitly authorized the shared model contract; the user separately authorized Member 2's exploratory baseline work. Member 1 is technically complete and ready for handoff under the user's criteria: correct mathematics, verified simulation/data pipeline, quantified source discrepancies and consistent numerical conventions. Member 2's no-OCT schedule and discrete-consistent FBSM are implemented against this contract and are pending integration review. Exact workbook reproduction is not an acceptance requirement. Member 3's improved optimizer and the final comparative optimization are not implemented or validated. Academic approval and submission readiness remain separate and unconfirmed. Instructor approval, healthcare fit and team/individual eligibility remain unconfirmed.

## Primary team experiment configuration

Use **exact propagation with left-held control on a daily grid**, `time=np.arange(129,dtype=float)` (0 through 128 days, 129 nodes and 128 effective intervals). Set initial fitness, fatigue and performance offset explicitly to zero for the original scenarios. Use `athlete_parameters("athlete_1")` or `athlete_parameters("athlete_2")`. Pass settings `{"method":"exact","control":"left","time_unit":"day","load_unit":"percent","state_unit":"arbitrary"}`.

`load[i]` applies on `[time[i],time[i+1])`; the final stored value has no state or objective integral effect. Copy the last effective load into that final bookkeeping node. In a new optimizer, `load[0]` is the first interval decision, not the workbook's zero placeholder. For primary experiments use the same grid, control representation, initial states, parameters and exact interval integrals in both optimizers. The one-day grid matches the source reporting resolution and is simple to audit; it is a finite approximation of the continuous control problem, not proof of grid-independent optimality. Member 2 implemented and ran grid refinement against the analytical continuous control; see `docs/MEMBER_2.md` and `report/member_2.md`. Member 3 must use the same numerical conditions, except for explicitly approved experimental modifications.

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

## Optimizer/evaluation contracts and implementation status

The Member 2 baseline uses the first signature below. Its result has the shared trajectory, objective value, `metrics=None`, convergence/status/iteration fields, diagnostics and metadata. Exact options and failure behavior are documented in `docs/MEMBER_2.md`. The improved optimizer and evaluation APIs remain **unimplemented proposals**:

```text
baseline.solve_fbsm(time, parameters, initial_state, objective, bounds, numerical_settings, options)
improvement.solve_improved(time, parameters, initial_state, objective, bounds, constraints, numerical_settings, options)
evaluation.summarize(trajectory, objective, bounds, numerical_settings, constraints=None)
evaluation.compare(baseline_result, improved_result, comparison_plan)
```

`objective` must explicitly identify A and the objective definition, `bounds` lower/upper percentage points. Evaluation may need a separate evaluation-settings argument when implemented; no implicit field in the current simulator settings is authorized. Member 3 should coordinate that change with Member 2 and the lead.

Proposed optimization result dictionary: `trajectory,objective_value,metrics,converged,status,iterations,diagnostics,metadata`. Before evaluation, `metrics=None` and evaluation status `not_evaluated`. Failure keeps converged false and unavailable values None; any partial trajectory is labeled partial. Metadata must include parameters, initial state, scenario, objective, bounds/constraints, time grid, numerical settings, solver options and versions. `summarize` must not mutate its input. `compare` requires evaluated complete results for improvement claims, and retains failures separately.

For a primary comparison hold model, parameters, initial state, horizon, grid, units and control representation constant. Solver-only comparisons also hold objective and constraints constant. Changed-problem comparisons must list team-approved differences and compare common model metrics; different native objectives alone do not measure improvement. SLSQP, fatigue/recovery/load constraints and all final comparison scenarios remain pending team confirmation.

## Validation and known limits

See [equation provenance](MODEL_MATHEMATICS.md), [numerical evidence and tolerances](NUMERICAL_VALIDATION.md), [Member 2 method/results](MEMBER_2.md), [decisions](DECISIONS.md), and [handoff](MEMBER_1_HANDOFF.md). Member 1 mathematical tests pass at 1e-9 a.u. absolute tolerance; independent discrete source agreement is checked at 1e-8. Member 2's daily FBSM scenarios converged, with reported bounds and analytical/source comparisons; this does not establish exact full-source reproduction. No generalized Member 3 optimizer feasibility tolerance or near-zero efficiency threshold has been approved. The strict expected-failure source comparison remains visible.

Unresolved sources include traditional taper/state inconsistencies, residual OCT indexing/interpolation differences, positive-minimum beta totals, Sheet 19's Table S2 terminal mismatch and Sheet 20's one-unit identity error. Do not weaken tolerances or alter originals to resolve them. The implemented Member 2 baseline uses the verified continuous model; source reproduction and final academic readiness remain conditional. Member 3's future solver and evaluation must be coordinated with affected callers. Keep ownership unchanged; changes to this contract must be coordinated with affected callers and recorded. No staging, commits, pushes, merges or branch switches are authorized.


Portable test evidence and publication checks: `.venv\Scripts\python -m scripts.member_1_checks`. Raw local logs remain under ignored `tmp/member_1_review/`; published evidence uses relative paths. To run only correctness/data checks, use `.venv\Scripts\python -m pytest -m "not source_reproduction"`. The full suite retains the strict expected reproduction failure.
