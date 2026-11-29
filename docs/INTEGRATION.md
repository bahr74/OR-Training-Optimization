# Integration plan

## Provisional interfaces

These are proposals for team review, not callable APIs. Do not implement them during setup. Member 1 coordinates contract changes before dependent work. All inline file paths are relative to the repository root. Read `docs/DECISIONS.md` and `docs/PROGRESS.md`; record accepted contract decisions and actual integration checks there.

| Module / proposed signature | Input | Output / owner |
| --- | --- | --- |
| `model.simulate(time, training_load, parameters, initial_state, numerical_settings)` | Explicit grid, load, model parameters, initial state and simulator settings | Trajectory dict; Member 1 |
| `baseline.solve_fbsm(time, parameters, initial_state, objective, bounds, numerical_settings, options)` | Shared simulator settings plus separate FBSM options | Optimization result dict; Member 2 |
| `improvement.solve_improved(time, parameters, initial_state, objective, bounds, constraints, numerical_settings, options)` | Same core settings plus approved constraints and solver options | Same result schema with constraint diagnostics; Member 3 |
| `evaluation.summarize(trajectory, objective, bounds, numerical_settings, constraints=None)` | Shared trajectory and explicit metric/feasibility settings | Summary dict containing metrics and diagnostics; Member 3 |
| `evaluation.compare(baseline_result, improved_result, comparison_plan)` | Evaluated results and an explicit plan of common settings and approved differences | Comparison table including validity/status; Member 3 |

No data loader is implemented or assigned an API yet. Member 1 should propose a small reader in an existing owned file or a justified new module after inspecting the workbook. Keep source-specific parsing separate from numerical equations.

## Proposed data conventions

- `time`: finite, strictly increasing 1-D NumPy array, in days, length `N`. Proposed solver grid includes 0 and `T`.
- `training_load`: proposed length `N` array in percentage points (0-100 scale, not 0-1). **Provisional:** nodal values and interpolation / interval application must be agreed before coding. A workbook's day-zero value must not automatically become the mathematical initial control.
- `parameters`: explicit `tau1`, `tau2`, `k1`, `k2`, all positive; use source units. No hidden defaults.
- `initial_state`: `fitness`, `fatigue`, `performance_offset`; validate the relation between initial performance and initial states. Original zero-state cases are straightforward; generalized nonzero cases need review.
- `objective`: explicit `A` and objective definition identifier. Separate the squared-load penalty from cumulative unsquared load as an evaluation metric.
- `bounds`: explicit `lower`, `upper` in the same load units. Constraints and their units must be named; no assumed clinical threshold.
- Trajectory dict: `time`, `training_load`, `fitness`, `fatigue`, `performance`, each length `N`. Reuse the same schema for both methods.
- `numerical_settings`: shared simulator integration method, integration tolerances where applicable, control interpolation/interval convention, metric quadrature and feasibility/near-zero tolerances. The explicit `time` input defines the output grid; metadata must also record any internal integration grid or adaptive stepping. Exact values and supported methods remain pending; do not add hidden defaults. Solvers pass the same settings to `src/model.py`; `options` holds optimizer-only settings such as iteration limits, stopping norm and relaxation.
- Optimization result dict: `trajectory`, `objective_value`, `metrics`, `converged`, `status`, `iterations`, `diagnostics`, `metadata`. On successful optimization `objective_value` is the method's native objective. Before evaluation, `metrics` is `None` and `diagnostics.evaluation_status` is `not_evaluated`. Metadata records scenario ID, method, parameters, initial conditions, objective, bounds/constraints, time grid, numerical settings, solver options and environment versions. Diagnostics record residuals and constraint violations. On failure, unavailable fields stay `None` and `converged` remains false; partial trajectories, if available, must be labeled partial.
- `summarize()` returns `objective_value`, `metrics`, and `diagnostics` without modifying its input. The caller attaches these evaluated fields to the result. Metrics include `terminal_performance`, `cumulative_training_load`, and `training_efficiency`. Evaluation diagnostics include evaluation status, feasibility checks and efficiency status. `compare()` requires evaluated, complete results for ordinary comparisons; failed/partial runs are reported as such and excluded from improvement claims. It does not silently run solvers or invent missing metrics.
- Proposed processed table columns: `scenario_id`, `method`, `time_days`, `training_load_pct`, `fitness`, `fatigue`, `performance`. Source mapping records workbook, sheet, row/cell ranges and any conversion. Do not force partial source sheets into full trajectories by inventing missing states.
- Derived files go to `data/processed/`; original workbook is read-only. Use stable scenario identifiers agreed by the team and distinct names for original vs improved artifacts.

## Numerical decisions requiring agreement

Choose grid spacing, nodal/interval semantics, interpolation, integration scheme, cumulative-load quadrature, stopping norm, tolerances, maximum iterations and any relaxation rule. Distinguish the paper's published convergence criterion from the team's operational norm. Record any departures as departures. Use explicit absolute and relative reference tolerances after investigating numerical precision and source conventions, not tolerances chosen solely to make checks pass.

Source spreadsheets include day-zero load zeros even under positive lower-bound scenarios and small deviations from bound values at later times. The no-OCT first-day values also require alignment review against continuous dynamics. Preserve originals and explain discrepancies; do not assert exact reproduction before resolving them.

The paper Section 2.3 describes a taper ending at 30, but workbook Sheets 1 and 12 end at 25. Keep both pieces of evidence and decide/document a reproduction interpretation before experiments. See `docs/DATA_INVENTORY.md` and `docs/DECISIONS.md`.

## Metrics and fair comparisons

The original training efficiency coefficient is terminal performance divided by cumulative unsquared training load (paper Table 1 and supplementary Tables S1-S2). Report both inputs alongside the ratio. For exactly zero cumulative load, `training_efficiency` is `None` and `diagnostics.efficiency_status` is `undefined_zero_load`; export it as null/blank with that status, never as zero or infinity. A team-agreed near-zero threshold may later use `undefined_near_zero_load`. Its value remains pending. Invalid negative loads must be flagged under the approved bounds rather than hidden by ratio handling. Quadrature/day-sum conventions must be recorded before reproducing the published cumulative loads. The squared-load objective penalty is a separate quantity.

A provisional `comparison_plan` is a plain dict listing the common scenario/model settings, the approved objective/bound/constraint differences with a decision reference in `docs/DECISIONS.md`, and common evaluation metrics. Hold parameters, horizon, initial conditions, units, simulator, control convention and numerical resolution/settings constant for a primary comparison. For a solver-only comparison, hold objectives and constraints constant too. For an approved changed-problem comparison, explicitly identify the changed objective or feasible set; do not reject it merely because those approved fields differ. Unapproved differences invalidate the comparison. Sensitivity runs belong to separately labeled scenarios.

Report each method's native objective with its definition. Do not interpret a numerical difference between different objectives as improvement; use the common physical/model metrics or an explicitly defined common evaluation objective. Disclose convergence, feasibility and tradeoffs. If different numerical settings are later approved, report a separate sensitivity/convergence analysis rather than presenting them as a controlled primary comparison. This plan is provisional, not approval of a particular improvement.

## Module dependencies and integration order

`src/model.py` has no dependency on either optimizer. Both `src/baseline.py` and `src/improvement.py` call `src/model.py`; `src/evaluation.py` consumes their common output. Do not make baseline depend on improvement. Keep plotting and file output outside the pure simulator unless later agreed. Member 3 should coordinate metric definitions with Member 2 before baseline validation, while final comparative experiments wait for the validated baseline and approved improvement.

1. Record prerequisite approvals and accept source/data mapping.
2. Review Member 1's equations, units, proposed contracts and model checks.
3. Integrate Member 2's original no-OCT and FBSM cases; compare to analytical control and source outputs.
4. Freeze a documented baseline and settings for comparison; identify unresolved discrepancies.
5. Confirm the improvement and solver as a team, then integrate Member 3's implementation.
6. Evaluate both under consistent settings, review failures, and build final artifacts and contribution records.

## Testing strategy, future work

- Member 1: input errors, zero-load decay, known forcing solutions, performance identity and grid refinement; source workbook mapping and immutable hashes.
- Member 2: source scenarios, load feasibility, terminal/adjoint conditions, iteration limits and failure reporting; analytical control agreement from supplementary Eq. (S25); trajectory and table comparisons with declared tolerances.
- Member 3: approved added-constraint feasibility, inactive-constraint agreement where applicable, solver failure cases, consistent metric calculation and comparisons.
- Integration: both methods use the same simulator, horizon, states and parameter/numerical settings; refuse unapproved differences. Report convergence, terminal performance, cumulative load, training efficiency, native objective and approved fatigue/constraint metrics. Verify zero-load efficiency status, evaluate-before-compare behavior and declared objective/constraint differences. Do not equate squared-load objective penalty with unsquared cumulative load.
- Run future checks from the root with `python -m pytest`; report passes, failures, skips and blockers separately. No research tests exist or have been executed at setup.

## Git collaboration, proposed future workflow

Use the existing repository root. The redundant nested `OR-Training-Optimization/` directory contained only an empty `.git/` directory, with no valid Git repository, unique files or independent history. Both empty directories were rechecked and removed with user approval using non-recursive deletion. No nested-directory ignore rule is needed. The exact path `/references/supplementary_92086.zip` is ignored because its original DOCX/XLSX members are already retained for Git; the ZIP remains local and its URL/hash remain in `references/SOURCES.md`. Existing `origin` configuration is retained, but remote accessibility was not tested. Initial status reported no commits on `main` and an unavailable tracking reference; this is not proof that the remote repository is absent.

After explicit authorization for Git changes, agree task branches such as `member-1/model`, `member-2/baseline`, and `member-3/improvement`. Keep changes small and within ownership; request integration review for shared contracts, resolve conflicts with file owners and run relevant checks before merging. Do not regenerate or resave source files. Do not force push. No branch, commit, push, or remote setup is part of this task.

## Final review checklist

- [ ] Instructor paper approval, healthcare eligibility and individual submission arrangement recorded.
- [ ] User implementation authorization and team improvement/solver decision recorded.
- [ ] Equations, parameters, units and analytical reference checked against originals.
- [ ] Data sheet/cell mapping, numerical conventions and tolerances agreed.
- [ ] Baseline and improved methods share the model and comparable settings.
- [ ] Convergence and feasibility reported; source discrepancies explained.
- [ ] Results are reproducible, labeled as simulations and linked to run settings.
- [ ] Paper contains methodology, results, limitations, healthcare/OR discussion and references.
- [ ] Individual contributions and regular progress documented.
- [ ] Final submission includes mini paper(s), Python code and main reference.
