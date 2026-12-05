# Bonus study: preferences, uncertainty, adaptation and optimizer surrogates

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

## Scope and methodology

This owner-authorized extension starts from validated core commit `3f73f60`
and reuses Yang and Lin's fitness-fatigue dynamics [1]. It preserves the five
production modules, original source inputs, core numerical evidence and current
submission artifacts. The final consolidated paper and presentation now summarize these saved results. Individual allocation of the joint bonus
work remains a team decision; no new individual contribution is inferred.

All main OR experiments use both illustrative athlete parameter sets, 128 daily
intervals, exact left-held propagation, bounds 0..100 and A=0.0003. Recovery is
limited to 20 every seventh day, and consecutive load changes to 30 pp. The
reference nominal fatigue caps are 1600 and 800 a.u. These settings are
hypothetical policy choices rather than clinically validated limits.

### Multi-objective method

For each fatigue ceiling epsilon, an LP maximizes terminal performance subject
to the fixed recovery/ramp restrictions. A second LP minimizes peak fatigue
while retaining that primary optimum within 1e-7 a.u. The reported original
effort-penalized J is an additional metric, not the LP objective. Fifty main
experiments cover 25 ceiling levels per athlete. Actual simulated peaks are
used for dominance filtering; numerical performance/fatigue tolerances are 1e-6.

The resulting frontier is a sampled epsilon-constraint frontier, not a complete
enumeration of every continuous Pareto point. The illustrative balanced point
minimizes Euclidean distance to the normalized sampled ideal. Its equal-importance
preference is explicit and is not universally optimal.

### Robust method

Finite-scenario max-min optimization introduces z and enforces z<=J_s(w) for
every scenario, with one common load vector and scenario-wise restrictions.
SLSQP uses the existing state-response matrices and analytical objective gradients.
The scenarios have nominal tau2, 0.8 times tau2 and 1.2 times tau2. The same
absolute fatigue cap is used in every scenario and for every comparator.
These three hypothetical cases are not a statistical uncertainty distribution.

### Rolling horizon

Actual daily loads are executed and the exact simulator updates the athlete's
state. Remaining days are reoptimized to the original competition date.
Nonzero state memory, performance offset, calendar recovery days and the
previous actual-load boundary are preserved. Future disturbance rules never
reach the optimizer. Fixed/adaptive methods receive identical exogenous rules.
Failure stops the trial without resetting states or relaxing restrictions;
partial metrics are distinguished from competition-day outcomes.

### Synthetic optimizer surrogate

A seeded 12-scenario pilot preceded 180 complete synthetic configurations. Eight
inputs vary time constants, response gains, A, fatigue cap, recovery limit and
daily-change limit. The SLSQP teacher generated 128 effective load targets per
configuration. Only converged, independently feasible solutions are retained.
All 180 attempted labels were valid; zero were rejected. Data generation took
33.96 seconds, separate from the pilot and model fitting.

The whole-scenario split is 126 training, 27 validation and 27 test rows.
Input scaling is fitted on training rows only. Validation MAE selects Ridge
alpha 10 from three values, and an 8-32-128 MLP from two hidden widths. A bounded
sigmoid output link keeps raw decoded predictions in the physical 0..100 domain.
Endpoint teacher labels use finite logit encoding but stored targets are unchanged.
Raw scheduling feasibility is measured before a separately reported L1 LP repair.
Repaired neural predictions initialize unchanged core SLSQP. Three alternating
cold/warm repetitions per scenario include feature extraction, inference, repair
and final optimization in the warm end-to-end time. One BLAS thread is used.
Models are resident in memory; disk loading, optional comparison solves and
dashboard rendering are outside this numerical-query benchmark.

## Results

### Sampled Pareto results

All 50 main LP configurations are feasible, giving 19 and 20 distinct sampled
nondominated points. Two separate initial-fatigue/cap conflict probes are
correctly infeasible. The largest primary-optimum loss in the lexicographic
stage is about 1.00001e-7 a.u., below the 1e-6 verification tolerance.

| Athlete | Point | Actual peak fatigue | Terminal performance |
| --- | --- | ---: | ---: |
| 1 | Balanced | 750.000 | 347.965 |
| 1 | High performance | 1454.445 | 636.246 |
| 2 | Balanced | 375.000 | 791.829 |
| 2 | High performance | 764.373 | 1460.891 |

Both low-fatigue endpoints are zero training with zero terminal performance.
Compared with the original effort-penalized moderate schedules, the pure-performance
endpoints have higher terminal performance but lower original J. This difference
reflects a changed objective, not an unconditional improvement in the original problem.

### Robust results

| Athlete/method | Nominal J | Worst J | Worst performance | Largest scenario fatigue | Feasible throughout scenario set |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 nominal | 481.780 | 291.411 | 412.509 | 1724.609 | No |
| 1 robust | 447.979 | 304.880 | 404.050 | 1600.000 | Yes |
| 2 nominal | 1271.164 | 1151.431 | 1314.633 | 903.137 | No |
| 2 robust | 1167.617 | 1074.474 | 1207.582 | 800.000 | Yes |

Both robust schedules satisfy all tested scenario restrictions. Athlete 1 gains
worst-case J while losing nominal J and worst-case performance. Athlete 2 gains
scenario feasibility at objective/performance costs. Its infeasible nominal
comparator cannot be treated as a robust-feasible upper benchmark.

Single-scenario robust runs agree with nominal SLSQP. Scenario-specific optimal
references show that the robust schedule is close to the slow-recovery endpoint
(maximum load differences approximately 0.000921/0.000280 pp). Since only tau2
varies with nonnegative training, the scenarios are ordered by fatigue. This is
a simple worst-case endpoint example; no general scenario-switching advantage
or empirically calibrated uncertainty protection is demonstrated.

### Adaptive results

Twenty-four fixed/adaptive trials cover six disturbance rules for both athletes.
Twenty-two trials finish; the two adaptive day-6 overload trials stop before
day 7 because actual load 95 cannot transition to recovery load at most 20 with
a 30 pp limit. Their terminal performance and full-horizon J remain unavailable.
No-disturbance adaptive schedules agree with the initial optimum within 1e-12 pp.

For missed/multiple events, fixed schedules produce one additional violation on
an undisturbed following day; adaptation removes it. All adaptive runs have zero
new violations on executed undisturbed days. Whole-schedule feasibility can
still be false because the exogenous day already violated a restriction.

For Athlete 2 after the missed day, fixed/adaptive terminal performance is
1432.953/1429.201, and J is 1269.870/1268.008. Adaptation pays a performance
cost to restore a feasible transition. In the increased-workload example it
produces a small gain instead. The extension demonstrates valid recourse, not
universal performance improvement.

### Held-out surrogate results

| Test method | Mean load MAE (pp) | Mean load RMSE (pp) | Fully feasible cases |
| --- | ---: | ---: | ---: |
| Ridge raw bounded-link model | 6.026 | 10.046 | 0/27 |
| MLP raw bounded-link model | 6.154 | 9.604 | 0/27 |
| MLP plus L1 repair | 5.011 | 8.452 | 27/27 |
| MLP, repair and SLSQP | 0.000009 | 0.000025 | 27/27 |

Raw inference is about 0.5 ms, but it does not produce feasible schedules.
The largest raw MLP test fatigue, recovery and ramp violations are approximately
193.18 a.u., 20.20 pp and 58.85 pp. A lower raw objective gap is not valid regret
when the prediction violates the feasible set. Repair alone is feasible but
loses about 43.31 J units on average. Final numerical optimization restores
objective agreement; maximum held-out warm-start absolute J difference from
the teacher is approximately 2.15e-10.

Recorded mean per-scenario median end-to-end times are 0.1781 s for cold SLSQP
and 0.1551 s for MLP+repair+SLSQP: a roughly 12.96% mean reduction. Paired median
speedup is about 1.118 times, with a faster warm run in 17/27 scenarios. Mean
iterations decrease from 18.26 to 13.93. These are local benchmark observations,
not universal speed guarantees or a statistical deployment claim. Offline fitting
of all five candidate models took about 1.19 s; dataset generation and the pilot
cost additional time. An optimistic preparation-cost break-even is roughly 1650
similar queries, excluding validation and deployment overheads.

Eight separate OOD configurations use parameter multipliers 1.25..1.35.
Raw neural MAE increases to 13.36 pp, versus 8.64 pp for Ridge; neither raw model
is feasible. Ridge also has slightly lower in-distribution test MAE, while MLP has lower RMSE. Thus neural accuracy is not uniformly superior. The measured
practical value is a modest, scenario-dependent numerical warm start. The AI
does not replace the validated optimizer or predict physiological fatigue.

## Dashboard and validation

One local Streamlit app integrates eight methods, configuration controls,
trajectories, metrics, Pareto/scenario/adaptive/AI comparisons and CSV export.
Unsupported traditional/AI schemas produce visible errors. Native AppTest
exercises each supported backend plus loading and invalid-horizon handling.
Exact combined regression results, dependency versions, source/code fingerprints
and preserved core artifact checks are in
`results/tables/bonus/bonus_validation.json`. Core mathematical verification,
publisher-source reproduction and physiological validation remain distinct.

The combined regression suite has 286 passing tests and one preserved strict
expected source-reproduction failure, with no unexpected failures, warnings or
skips. It includes 31 new bonus tests. All 109 protected core/source/export/package
files match their before-work hashes; the core dependency lock and installed
core versions are unchanged. Independent exported-result replays passed. A
preliminary CSV cap/teacher-peak naming collision was corrected with distinct
teacher-prefixed metadata and a new round-trip schema regression; final data,
models and all AI results above use the corrected schema.

## Discussion and limitations

The OR contributions are a dominance-checked preference study, finite-scenario
feasibility protection and causally valid adaptive recourse. They extend the
questions the core project can ask while preserving its equations. The ML study
adds an explicitly limited optimizer approximation and a fair warm-start benchmark.

Limitations include illustrative model parameters, hypothetical uncertainty and
disturbances, finite frontier resolution, ordered robust scenarios, a small fixed-seed
synthetic dataset, limited OOD testing and one computer's timings. Ridge warm
starts were not benchmarked, so the measured warm-start benefit cannot be claimed
to require a neural model. Individualized parameter estimation, real wearable
data, clinical testing and production deployment were not performed.

Team 4/reference/OCT approval is confirmed by the owner-supplied approval record.
The experimental thresholds remain hypothetical rather than clinically validated.
No bonus implementation establishes safety, injury prevention or clinical efficacy.
The new final exports incorporate the results; the protected core ZIP remains unchanged.

## Evidence and references

Reproduce with `scripts/bonus_analysis.py` and `scripts/train_surrogate.py`.
Numerical tables are under `results/tables/bonus/`; synthetic label inputs are
under `data/processed/bonus/`; figures are under `results/figures/bonus/`.
`docs/BONUS_GUIDE.md` explains protocols and `docs/CODE_REVIEW_GUIDE.md` explains
code, public functions, pseudocode, review questions and the live demonstration.

[1] Yang, Y., and Lin, C.-Y. (2025). Feasibility of Using Optimal Control Theory
and Training-Performance Model to Design Optimal Training Programs for Athletes.
https://doi.org/10.32604/cmes.2025.064459

[2] Scikit-learn documentation, MLPRegressor and train-only preprocessing:
https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html

[3] Streamlit native app testing documentation:
https://docs.streamlit.io/develop/api-reference/app-testing
