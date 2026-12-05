# Bonus extension guide

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

## Scope and starting point

The owner authorized these extensions on 4 December 2026. The validated core
is commit `3f73f60`; the peeled annotated tag `v1.0-core` resolves to that same
commit. The five production modules, original sources, core evidence, manuscript
exports, presentation and existing submission ZIP are preserved. Bonus outputs
are separate. Instructor/reference approval, healthcare eligibility, individual
assessment arrangements and final threshold acceptance remain unconfirmed.

This is a numerical scheduling study. Source workbook rows and new ML labels
are simulations, not athlete measurements. No clinical effectiveness, injury
prevention or physiological fatigue prediction is demonstrated.

## Setup and execution on Windows

From the repository root, reuse the validated research environment:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install --disable-pip-version-check -r requirements-bonus.txt -c requirements-member1-lock.txt
python -m scripts.prepare_sources
python -m scripts.bonus_analysis
python -m scripts.train_surrogate --samples 180
python -m pytest -p no:cacheprovider -ra
python -m streamlit run app.py
```

For a clean environment, first follow the core installation instructions in
`README.md` and `docs/REPRODUCIBILITY.md`, then install the bonus requirements
with the core constraint file. Do not upgrade core packages to resolve an
installation conflict. All core lock versions remained unchanged in this run.
The additional tested distributions are pinned in `requirements-bonus.txt`.
The recorded environment is Python 3.12.10, scikit-learn 1.9.1, joblib 1.6.0,
Streamlit 1.68.0 and threadpoolctl 3.6.0.

Individual workflows:

```powershell
python -m scripts.bonus_analysis --section pareto
python -m scripts.bonus_analysis --section robust
python -m scripts.bonus_analysis --section rolling
python -m scripts.train_surrogate --samples 180 --generate-only
python -m scripts.train_surrogate --reuse-dataset
```

The final two commands separate expensive teacher-label generation from model
training/evaluation. Dataset fingerprints are checked before reuse. Do not run
the core submission-package builder or export scripts during bonus review.
The existing core submission ZIP must remain unchanged.

## Shared mathematical foundation

Paper Eqs. (5), (6) and (8) define fitness, fatigue and performance:

\[
f'=-f/\tau_1+k_1w,\qquad u'=-u/\tau_2+k_2w,\qquad p=p_0+f-u.
\]

The original objective is
\[
J=f(T)-u(T)-A\sum_i h_iw_i^2.
\]

The daily experiment has 129 time nodes and 128 effective decisions. The last
stored load is bookkeeping. Exact left-held propagation is reused. The core
builder supplies matrices \(F,U\), offsets and the objective coefficients:

\[
f=c_f+Fw,\quad u=c_u+Uw,\quad J=c+g^Tw-A\sum_i h_iw_i^2.
\]

`src/bonus/common.py` only adapts configuration dictionaries, calls the original
simulator/evaluator and provides the small previous-load boundary solver. It
does not replace the mathematical model. Both primary athlete sets use A=0.0003,
bounds 0..100, weekly recovery loads at most 20 and a 30 pp daily-change limit.
Nominal absolute fatigue caps are 1600 and 800 a.u. All thresholds are hypothetical.

## 1. Multi-objective optimization

**Problem and value.** A decision maker may prefer lower peak fatigue even if
terminal performance decreases. The original sensitivity plots alone did not
construct a dominance-checked frontier.

**Mathematical idea.** For each epsilon, maximize pure terminal performance
subject to peak fatigue at most epsilon and the same recovery/ramp restrictions.
This is an LP because states are affine in daily loads. It does not maximize J.
A second LP minimizes an auxiliary peak-fatigue variable while preserving the
primary performance optimum within 1e-7 a.u. Both objective values and feasibility
are checked with 1e-6 tolerances. Duplicate and dominated sampled outcomes are
removed using 1e-6 a.u. performance and fatigue tolerances.

**Inputs/output.** `pareto_frontier(config, ceilings)` returns every attempted
LP, indices of nondominated results and selected outcomes. Actual simulated peak
fatigue is used on the horizontal axis, not the requested ceiling. Original J
and cumulative load remain additional reporting metrics.

**Experiment and findings.** Twenty-five evenly spaced ceilings from zero to
the nominal reference equilibrium were tested for each athlete, with other
restrictions fixed. All 50 main runs were feasible. There are 19/20 distinct
nondominated sampled outcomes. Two separate probes with initial fatigue 1 and
ceiling 0 are correctly infeasible; these are not mixed into the frontier.

| Athlete | Selected point | Actual peak fatigue | Terminal performance |
| --- | --- | ---: | ---: |
| 1 | Low fatigue | 0.000 | 0.000 |
| 1 | Illustrative balanced | 750.000 | 347.965 |
| 1 | High performance | 1454.445 | 636.246 |
| 2 | Low fatigue | 0.000 | 0.000 |
| 2 | Illustrative balanced | 375.000 | 791.829 |
| 2 | High performance | 764.373 | 1460.891 |

Balanced means minimum Euclidean distance to the ideal point after separately
normalizing performance and fatigue over the sampled outcomes. This is an
illustrative equal-importance preference rule, not a universally best schedule.
The zero-training endpoint is mathematically valid, not a practical recommendation.
The finite grid samples a Pareto frontier; it does not enumerate every continuous
frontier point or establish clinical fatigue limits.

Evidence: `results/tables/bonus/pareto_summary.csv`,
`results/tables/bonus/pareto_selected_trajectories.csv`,
`results/tables/bonus/pareto_infeasibility_probes.csv` and the paired Pareto/state
figures under `results/figures/bonus/`.

## 2. Robust optimization

**Problem and value.** A nominal schedule may violate restrictions if the
athlete responds differently from the assumed parameter set.

**Mathematical idea.** Use one common schedule and one worst-case variable z:
\[
\max_{w,z}z,\qquad z\le J_s(w)\ \forall s.
\]
Bounds, recovery, ramp and fatigue restrictions hold for every scenario. All
scenarios use the same absolute cap. SLSQP receives analytical objective
gradients and exact linear state constraints from the original builder.

**Inputs/output.** `solve_robust(config, scenarios)` returns the common load,
nominal metrics, independently simulated scenario metrics, worst J, epigraph
residual, convergence status and timing. Tau2 is nominal, 20% shorter and 20%
longer. These ranges are hypothetical assumptions, not confidence intervals.

| Athlete/method | Nominal J | Worst J | Worst performance | Largest scenario fatigue | Feasible in all scenarios |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 nominal | 481.780 | 291.411 | 412.509 | 1724.609 | No |
| 1 robust | 447.979 | 304.880 | 404.050 | 1600.000 | Yes |
| 2 nominal | 1271.164 | 1151.431 | 1314.633 | 903.137 | No |
| 2 robust | 1167.617 | 1074.474 | 1207.582 | 800.000 | Yes |

**Interpretation and limitations.** Robustness restores tested scenario-wise
feasibility. Athlete 1 also gains worst-case J, but worst-case performance falls.
Athlete 2 loses worst-case J as well as nominal performance. The nominal
comparator is infeasible in the slow-recovery scenario, so its higher objective
is not an achievable robust-feasible benchmark. Do not claim universal gains.

These three scenarios are ordered: longer tau2 produces more fatigue for the
same nonnegative training. The slow-recovery scenario is therefore the tested
worst case. Scenario-specific perfect-information optimizations confirm that
the robust result closely matches that endpoint; this experiment is a simple
robust planning example, not evidence of difficult scenario switching.
Single-scenario robust runs agree with nominal SLSQP within declared tolerances.

Evidence: `results/tables/bonus/robust_summary.csv`,
`results/tables/bonus/robust_scenario_evaluation.csv`,
`results/tables/bonus/robust_single_scenario_checks.csv`,
`results/tables/bonus/robust_perfect_information.csv` and robust schedule figures.

## 3. Rolling-horizon adaptation

**Problem and value.** Missed or unexpectedly large training loads can invalidate
the rest of a fixed plan, especially near recovery days.

**Implementation.** Execute today's actual load, update states with `simulate`,
then optimize only the remaining intervals to the original competition date.
Past training effort is constant in future decisions. Nonzero fitness/fatigue
and the performance offset are retained. Recovery days are translated to local
remaining indices; they are not moved to different calendar days.

The first newly planned load must lie within D of the previous actual load.
The original solver has no previous-load argument. A small bonus helper adds
that boundary using the existing builder, an LP feasibility check and SLSQP.
It handles a single remaining interval. Core interfaces remain unchanged.

**Failure policy.** If replanning fails, stop that trial, keep all executed data
and report the reason. No state reset, hidden constraint relaxation or fabricated
terminal result is used. A failed trial's prefix metrics are explicitly partial.
Disturbed actual loads outside the simulator's physical 0..100 domain are
clipped with a separate recorded flag; other scheduling violations remain visible.

**Experiment.** Both athletes use identical exogenous rules for fixed/adaptive
methods: no disturbance; missed day 49; actual load 95 on day 50; half load on
day 75; multiple changes on days 20, 49 and 80; and a deliberate load 95 on
day 6. The adaptive planner only sees a rule when that day occurs. Future rules
never reach the optimization function.

**Findings.** There are 24 trials: 22 complete and two deliberately stopped.
The stopped adaptive trials cannot move from actual 95 on day 6 to recovery
load at most 20 on day 7 with a 30 pp change limit. No full-horizon objective
or terminal performance is assigned to them. Without disturbances, adaptive
loads match the original plan within 1e-12 pp. In missed/multiple cases, adaptive
planning removes the extra violation on the next undisturbed day. It cannot
erase the violation caused by the disturbance itself. Every adaptive trial
has zero new violations on executed undisturbed days. Performance need not improve.

For example, the Athlete 2 missed-day case has terminal performance 1432.953
under the fixed plan and 1429.201 with adaptation. The adaptive schedule pays a
performance cost to restore the feasible next-day transition. A large workload
case produces a small adaptive gain, not a universal pattern.

Evidence: `results/tables/bonus/rolling_summary.csv`,
`results/tables/bonus/rolling_daily_execution.csv`,
`results/tables/bonus/rolling_reoptimization.csv` and rolling trajectory figures.

## 4. Synthetic ML optimizer surrogate

**Problem and value.** Learn an approximate constrained schedule that may provide
a useful numerical initial guess. This is not a physiological prediction model.

**Data.** A 12-scenario pilot was followed by 180 seeded Latin-hypercube scenarios.
All 180 labels passed teacher convergence and independent feasibility checks;
zero were rejected. Each row is one complete scenario with eight inputs and
128 daily-load targets. Ranges are relative to both published parameter sets:
tau1/tau2 +/-15%, k1/k2 +/-10%, A log-uniform 0.00015..0.0006, fatigue cap
55..95% of that scenario's equilibrium, recovery load 10..30 and ramp 15..40.
They are hypothetical configurations. The horizon, initial state, bounds and
weekly recovery calendar are fixed. No publisher workbook row is treated as
a real-athlete training label.

**Training.** Seed 20261204 gives 126 train, 27 validation and 27 test scenarios.
No scenario's days appear in different splits. Input StandardScaler fits train
only. Ridge alpha is selected from 0.1, 1 and 10; MLP has one hidden layer with
32 or 64 units. Validation MAE selects Ridge alpha 10 and MLP width 32. The test
set is not used for model selection. The selected MLP has 8 inputs, 32 hidden
units and 128 outputs. L2 regularization and seeded L-BFGS keep it small.

The output link is explicitly 100*sigmoid(6*score). To make teacher endpoints
finite for logit encoding, 0/100 are encoded as 0.01/99.99; stored targets are
unchanged. Thus raw *decoded* predictions obey physical bounds by construction,
but recovery, fatigue and ramp feasibility is not guaranteed. This link is part
of the model, not an unreported postprocessing repair.

**Evaluation stages.** Independently simulate Ridge raw and MLP raw schedules.
Then separately solve an L1 nearest-schedule LP for MLP repair. Finally use that
feasible repaired vector as the initial guess for unchanged core SLSQP. The
warm-start timing includes feature construction, inference, repair and SLSQP.
Cold/warm runs alternate order for three repetitions on the same machine with
one BLAS thread. Dataset generation/model fitting costs are separate.
Models are already in memory during these numerical-query timings; initial
disk loading and dashboard rendering are not counted as per-query solve time.

**Findings.** Test raw MAE is about 6.03 pp for Ridge and 6.15 pp for MLP.
Neither raw model yields a fully feasible test schedule: 0/27 each. LP repair
and final AI-assisted SLSQP produce 27/27 feasible outcomes. Repair alone has
about 5.01 pp MAE but loses roughly 43.31 J units on average. Final warm-start
optimization restores numerical objective agreement. Exact runtime values and
iterations are in `results/tables/bonus/ai_summary.csv`; do not infer solver
speed from raw inference time alone.

The separate eight-scenario OOD test increases model parameters to 1.25..1.35
times their bases. Raw MLP MAE increases to about 13.36 pp, compared with 8.64 pp
for Ridge; neither raw model is feasible. Neural accuracy is not uniformly
better. The local benchmark may show a modest warm-start advantage, but the
validated optimizer remains necessary. A few hundred synthetic rows do not
establish generalization to real athletes or arbitrary calendars/horizons.

**Artifacts and trust.** `data/processed/bonus/synthetic_scenarios.csv`,
`data/processed/bonus/rejected_scenarios.csv`, `data/processed/bonus/dataset_manifest.json`,
`data/processed/bonus/ood_scenarios.csv`, `results/tables/bonus/ai_scenario_split.csv`,
`results/tables/bonus/ai_evaluation.csv`, `results/tables/bonus/ai_timing_trials.csv`,
`results/tables/bonus/ai_validation_candidates.csv`, `results/tables/bonus/ai_manifest.json`
and `results/models/bonus/surrogate.joblib` preserve the evidence. Only load this
trusted local model with its recorded digest. Joblib/pickle is not a safe format
for untrusted uploads; a matching checksum alone does not make malicious content safe.

## 5. Integrated dashboard

**Problem/value.** One local interface makes the methods and their limitations
easy to demonstrate. It does not control training equipment or prescribe care.

**Inputs/output.** Select an athlete, parameters, horizon, bounds, A, fatigue
cap, weekly recovery load, daily-change limit and method. The eight modes cover
traditional training, original FBSM, constrained SLSQP and all bonus variants.
Results show loads, fitness, fatigue, performance, J, cumulative load, efficiency,
feasibility, comparisons and CSV downloads. Pareto, uncertainty, adaptation and
AI comparisons have specific additional views.

Traditional training requires 128 days. Surrogates require the exact fixed
training schema described above; unsupported inputs display a clear error.
FBSM/traditional modes evaluate but do not enforce selected extra restrictions.
Multi-objective input fatigue is the search maximum; the selected sampled
balanced point's actual cap is shown. Robust summaries report worst outcomes
over the tested scenarios. Incomplete adaptive metrics are labeled as prefixes.

**Verification and limits.** Native Streamlit AppTest checks app loading,
supported methods and invalid-horizon handling. The interface uses explicit run
buttons and caches, not optimization on every widget rerun. A research demo
does not establish clinical usability or production deployment readiness.

## Numerical checks and development findings

Targeted tests cover LP feasibility/objective semantics/dominance, robust
single-scenario equivalence/shared loads, rolling state/calendar/boundary/final
day/causality/failure cases, whole-scenario ML splitting/train-only scaling,
raw and repaired feasibility, serialization and dashboard integration.

A binding previous-load boundary initially exposed ~1e-12 pp roundoff: a strict
LP bound-order check incorrectly rejected a valid next recovery load. Only a
<=1e-9 pp bound-order conflict is snapped; original independent 1e-6 acceptance
tolerances are unchanged. Warm starts are projected onto interval bounds before
checking remaining linear restrictions. This removed a false SLSQP failure;
deliberate large boundary conflicts still stop. No test threshold was weakened.

Independent CSV replay also caught an input/output naming collision in a
preliminary surrogate run. The imposed fatigue cap and teacher peak are now
separate fields (`max_fatigue` and `teacher_max_fatigue`). All teacher outputs
carry a `teacher_` prefix, duplicate headers are rejected, and a CSV round-trip
test verifies the actual configuration features. The final dataset and models
were regenerated; preliminary AI scores are superseded and are not final evidence.

The final combined test counts, core hashes, package fingerprint, dependency
versions and CLI results are in `results/tables/bonus/bonus_validation.json`.
The strict expected publisher-source reproduction failure remains unchanged.

Final combined result: **286 passed, one strict expected failure**, with no
unexpected failures, warnings or skips. This includes 31 bonus tests and all
255 core passing tests. All 109 protected files match their before-work hashes;
every pinned core package version is unchanged and `pip check` passes. Independent
LP, robust-scenario, executed-state, teacher-label and raw-prediction replays
passed. All eight dashboard modes passed native AppTest and the loopback server
health check returned HTTP 200.

The corrected AI benchmark measured cold/warm mean end-to-end times of about
0.1781/0.1551 seconds: a 12.96% mean reduction. Paired median speedup is 1.118,
but only 17/27 test scenarios are faster. Mean iterations fall from 18.26 to
13.93. The final maximum warm objective discrepancy is about 2.15e-10. Including
the pilot, generation and five candidate fits, roughly 38 seconds of preparation
would need about 1650 similar queries to amortize these local mean savings.
This optimistic calculation excludes validation/deployment overhead and does
not show that a neural warm start is better than Ridge or a simple heuristic.

### Resumed handoff integrity verification

The interrupted handoff was completed from the saved working tree without
rerunning experiments, regenerating labels, retraining models or replacing
figures. Schema version 2 has unique headers and keeps the configured
`max_fatigue` input separate from `teacher_max_fatigue`. Seeded training/OOD
configuration inputs match the saved features, both model scalers match only
the corrected training rows, and dataset/model/source fingerprints agree.
The saved AI SVG bars and curves match an in-memory reconstruction from those
artifacts; the two PNG figures were also visually checked. All 15 saved AI
artifact files remained byte-identical during verification.

The saved JUnit XML contains 287 cases: 286 passes and the single preserved
strict source-reproduction xfail. No new test run was needed because the
verified code hashes and tested source files are unchanged. All 107 tracked
protected paths have no difference against `v1.0-core`, whose peeled commit
is `3f73f602d314c727fb08a0e3d6dac28b8ee071da`. All 109 protected file bytes also
match the before-work SHA-256 snapshot. The core submission ZIP is intentionally
untracked, so its preservation is established by its before/after fingerprint,
not by a nonexistent Git-tag copy. Full verification fields are in
`results/tables/bonus/bonus_validation.json`.

## Final presentation

The final HTML/PDF/PPTX exports now incorporate the saved bonus results.
Use `report/presentation_guide.md`: 11 main slides timed to 600 seconds and two
optional backups. HTML is primary; PPTX uses faithful full-slide images and notes.
No experiments or training were repeated for final document production.

## Primary implementation references

- Yang and Lin (2025): https://doi.org/10.32604/cmes.2025.064459
- Scikit-learn MLP documentation: https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html
- Scikit-learn preprocessing guidance: https://scikit-learn.org/stable/modules/neural_networks_supervised.html
- Streamlit app testing: https://docs.streamlit.io/develop/api-reference/app-testing
