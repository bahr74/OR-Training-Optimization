# Optimal Training Load and Fatigue Management: A Constrained Optimal Control Approach Using SLSQP

**Operations Research in Healthcare — Mini Research Paper**

**Team 4 — Approved reference and OCT methodology**

**Ahmed Attay Kamal — 1230011**

**Ali Mahmoud Ahmed — 1230338**

**Ahmed Hassan Bahr — 2210002**

Cairo University, Faculty of Engineering

Academic year 2026/2027 · 4 December 2026

Based on Yang and Lin (2025), DOI: 10.32604/cmes.2025.064459

## Abstract

Training scheduling requires a balance between fitness adaptation, accumulated fatigue and effort. We implement the fitness-fatigue optimal-control model of Yang and Lin (2025), reproduce traditional training and a discrete-consistent Forward-Backward Sweep Method (FBSM), and extend the original objective using constrained Sequential Least Squares Quadratic Programming (SLSQP). The main improvement represents intermediate fatigue ceilings, recovery-day limits and consecutive daily load-change restrictions. Across two illustrative athlete parameter sets, 24 original-problem validation trials and 40 comparative scenarios satisfy their numerical acceptance criteria. Moderate combined constraints reduce peak modeled fatigue by 27.27% and 23.56%, with terminal-performance reductions of 30.43% and 31.05%. Five extensions examine sampled Pareto trade-offs, finite-scenario robustness, rolling adaptation, optimizer surrogates and a local dashboard. All 50 main Pareto runs are feasible; robust schedules satisfy the tested scenarios; 22 of 24 rolling trials finish, with two conflicting cases correctly stopped. Raw Ridge and neural predictions are infeasible in all 27 held-out cases. Repair followed by SLSQP restores feasibility and objective agreement, with a local mean query-time reduction of 12.96%. These results demonstrate operational flexibility and explicit trade-offs. All data are simulated; physiological validity, injury prevention and clinical effectiveness remain unestablished.

**Keywords:** Operations Research; optimal control; fitness-fatigue model; FBSM; constrained SLSQP; robust optimization; decision support.

## 1. Introduction and research question

Exercise scheduling is a dynamic allocation problem: training contributes positively to longer-lived fitness and negatively to shorter-lived fatigue. A schedule that maximizes competition-day performance may contain abrupt changes or omit recovery opportunities. A related healthcare problem arises in supervised exercise and rehabilitation, where recovery and practitioner-defined restrictions matter. This study investigates the planning methodology; it does not evaluate patients or prescribe clinical exercise.

Yang and Lin [1] formulate athletic training as an optimal-control problem with bounded intensity, terminal performance and a quadratic effort penalty. Their approved 2025 paper supplies the reference model and FBSM baseline. We address the absence of explicit intermediate fatigue, periodic recovery and daily-change restrictions in the original bounded formulation.

**Research question:** How can these restrictions be added without changing the model or original objective, and what performance costs accompany their enforcement?

Our objectives are to verify the model, establish mathematical baselines, add meaningful scheduling constraints, compare matched solutions, and explore preferences, uncertainty and adaptation. The main improvement is the constrained formulation. The instructor's Team 4/reference/OCT approval is confirmed by the owner-supplied approval record; it is separate from clinical validation.

## 2. Mathematical model and source data

### 2.1 States, decisions and objective

The model in [1, Sec. 2] has fitness $f$, fatigue $u$, training load $w$ and performance $p$:

$$
\dot f(t)=-f(t)/\tau_1+k_1w(t),\qquad
\dot u(t)=-u(t)/\tau_2+k_2w(t),\qquad p(t)=f(t)-u(t).
$$

The original bounded problem maximizes terminal performance minus squared training effort:

$$
\max_{0\le w(t)\le100}J(w)=p(T)-A\int_0^T w(t)^2\,dt.
$$

Time is in days, load in percentage points (pp), and states in arbitrary model units (a.u.). Terminal performance $p(T)$ differs from the penalized objective $J$. Cumulative load is $\int w\,dt$, whereas the penalty uses $\int w^2\,dt$.

**Table 1. Published illustrative parameters and common settings.**

| Setting | Athlete 1 | Athlete 2 |
| --- | ---: | ---: |
| Fitness time constant $\tau_1$ (days) | 25 | 30 |
| Fatigue time constant $\tau_2$ (days) | 10 | 5 |
| Gains $(k_1,k_2)$ | (1, 2) | (1, 2) |
| Horizon $T$ (days) | 128 | 128 |
| Initial $(f,u,p_0)$ | (0, 0, 0) | (0, 0, 0) |
| Effort penalty $A$ | 0.0003 | 0.0003 |
| Training load domain (%) | 0–100 | 0–100 |

These sets are not calibrated measurements from participating athletes. Assumptions include linear response, fixed parameters, additive state effects and a scalar training stimulus. Sleep, illness, exercise type and physiological measurement error are absent.

### 2.2 Exact propagation and evidence sources

For $\dot x=-x/\tau+kw_i$ over a constant-load interval $h_i$, propagation is exact:

$$
x_{i+1}=a_i x_i+b_iw_i,\qquad a_i=e^{-h_i/\tau},\qquad b_i=k\tau(1-a_i).
$$

The grid has 129 nodes and 128 effective daily controls. Terminal stored load is bookkeeping, not another interval. Zero-load, constant-load and independent integration checks verify the simulator; analytical zero/constant-load error is approximately $9.1\times10^{-13}$ a.u. Each state is monotone within a held-load interval, so continuous peaks occur at interval endpoints.

The official supplementary workbook [5] contains 21 simulated worksheets and 2,709 records. Values, missing fields and original-file fingerprints are preserved. This is reference evidence, not physiological observation. A separate corrected schema-v2 dataset contains 180 synthetic optimizer-labelled configurations; it is not an expansion of the publisher dataset.

## 3. Baselines and constrained SLSQP

### 3.1 Traditional training and original FBSM

Traditional training applies 100% for 120 days, then an eight-day linear taper ending at 30%. Effective cumulative load is 12,485 pp-days. It is prescribed, not optimized. Every method uses the same exact simulator.

FBSM alternates forward propagation, backward adjoints and a relaxed projected update. Exact-discrete terminal adjoints are $(\lambda_{f,N},\lambda_{u,N})=(1,-1)$, with $\lambda_{x,i}=a_{x,i}\lambda_{x,i+1}$. The control target is

$$
w_i^{\mathrm{target}}=\operatorname{clip}_{[0,100]}
\left(\frac{b_{f,i}\lambda_{f,i+1}+b_{u,i}\lambda_{u,i+1}}{2Ah_i}\right).
$$

The positive fatigue term is consistent with its negative terminal adjoint. Original daily scenarios use relaxation 0.5 and control-change tolerance $10^{-6}$ pp. All eight converge. Linear response and strictly concave $J$ also give a clipped discrete analytical optimum, providing an independent check beyond agreement between iterative solvers.

### 3.2 Main improvement and fair comparison

States are affine functions of 128 daily decisions. SciPy SLSQP [2] minimizes $-J$ using analytical gradients. We add

$$
u_i\le U_{\max},\qquad w_i\le R\ \text{on recovery days},\qquad
|w_i-w_{i-1}|\le D.
$$

Recovery days are one-based: 7, 14, …, 126. These linear restrictions and box bounds form a convex polytope; strict concavity gives a unique optimum when feasible. Independent raw-violation checks use $10^{-6}$ pp for loads and $10^{-6}$ a.u. for fatigue. The scaled SLSQP problem uses $\mathrm{ftol}=10^{-11}$; solver success alone is insufficient.

Moderate caps are 1600/800 a.u., recovery at most 20%, and $D=30$ pp. Strict caps are 1200/600 a.u., recovery at most 10%, and $D=20$ pp. These are hypothetical policies, not clinical thresholds. A fatigue ceiling need not bind because other restrictions may reduce fatigue further.

Box-only SLSQP and FBSM share dynamics, grid, objective and bounds. All 24 cross-solver validation trials pass; maximum SLSQP control error against the discrete analytical reference is approximately $6.22\times10^{-13}$ pp. Constrained comparisons intentionally change feasibility. Their value is enforceable requirements and measured trade-offs, not a higher original optimum.

### 3.3 Published-source discrepancies

Mathematical verification does not establish exact reproduction of all publisher trajectories. The workbook's traditional taper ends at 25%, whereas the paper specifies 30%; indexing and continuous/impulse response conventions also differ. Some workbook trajectories remain inconsistent with the shared continuous model. These differences are retained, not corrected to force agreement. One strict expected source-reproduction test records this unresolved distinction.

## 4. Advanced methodological extensions

Five extensions reuse the validated simulator and constraints, with distinct objectives and acceptance meanings.

**Table 2. Extensions and interpretation boundaries.**

| Extension | Method and purpose | Boundary |
| --- | --- | --- |
| Multi-objective | Epsilon-constraint LP maximizes $p(T)$ under fatigue ceilings; a second LP minimizes peak at that optimum. | Sampled frontier; objective differs from $J$. |
| Robust | One common schedule maximizes $z$ with $z\le J_s(w)$ and restrictions in every scenario. | Finite hypothetical scenarios, not a statistical guarantee. |
| Rolling horizon | Execute actual loads, propagate states and reoptimize remaining days. | No access to future disturbances. |
| AI-assisted | Ridge/MLP predict loads; LP repair supplies a feasible SLSQP warm start. | Raw prediction, repair and final optimization evaluated separately. |
| Dashboard | Local Streamlit interface integrates eight methods and CSV export. | Research prototype, not clinical prescription. |

The Pareto study uses 25 fatigue ceilings per athlete with fixed recovery/ramp policies. Lexicographic refinement retains primary performance within $10^{-7}$ a.u.; dominance tolerance is $10^{-6}$. The balanced sample minimizes distance to the normalized ideal using equal importance. This is a preference choice, not a universally optimal schedule.

Robust cases vary fatigue recovery time: $\tau_2$, $0.8\tau_2$ and $1.2\tau_2$. Absolute caps remain 1600/800 a.u. for all scenarios and comparators. Worst objective and scenario feasibility are distinct outcomes. With only fatigue recovery varying under nonnegative load, scenarios are ordered; this is principally a slow-recovery endpoint example, not complex scenario switching.

Rolling optimization preserves state memory, previous actual load, recovery calendar and competition date. Fixed/adaptive methods receive identical exogenous rules. Failures stop without resetting states or relaxing restrictions; partial outcomes are not competition-day results.

The surrogate has eight inputs and 128 daily-load outputs. All 180 attempted teacher labels are converged and independently feasible. Whole-scenario train/validation/test sizes are 126/27/27. Scaling uses training rows only. Validation selects Ridge alpha 10 and an 8–32–128 MLP [3]. Bounded sigmoid decoding enforces the physical domain but not scheduling feasibility; an L1 LP repair is therefore separate. Timing uses resident models, one BLAS thread and three alternating cold/warm repetitions. Warm time includes inference, repair and final optimization, excluding loading and dashboard rendering.

## 5. Core experimental results

All 40 comparative scenarios, 36 matched comparisons and 22 nested-objective checks pass. Table 3 consolidates primary cases at $A=0.0003$.

**Table 3. Daily results; performance/fatigue in a.u., load in pp-days.**

| Athlete | Method | $p(T)$ | Peak fatigue | Cumulative load | $J$ |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | Traditional | 686.642 | 1999.988 | 12485.000 | 316.856 |
| 1 | Original FBSM | 866.561 | 1998.048 | 8009.985 | 657.798 |
| 1 | Combined moderate | 602.878 | 1453.084 | 5933.964 | 481.780 |
| 1 | Combined strict | 397.675 | 946.061 | 4207.022 | 338.023 |
| 2 | Traditional | 2055.261 | 1000.000 | 12485.000 | 1685.476 |
| 2 | Original FBSM | 2080.220 | 1000.000 | 10316.167 | 1797.678 |
| 2 | Combined moderate | 1434.366 | 764.373 | 7501.557 | 1271.164 |
| 2 | Combined strict | 934.968 | 500.163 | 5165.894 | 856.630 |

![Training and fatigue comparisons](../results/figures/final_delivery/core_trajectories.png)

**Figure 1.** Actual saved traditional, FBSM and moderate SLSQP trajectories for both athletes.

Moderate restrictions reduce peak fatigue by 27.27%/23.56%, cumulative load by 25.92%/27.28%, and terminal performance by 30.43%/31.05% for Athletes 1/2. Original $J$ also falls. These are costs of a smaller feasible set. Box-only SLSQP instead matches FBSM performance at 866.561/2080.220 a.u., with primary-case objective differences below $4\times10^{-7}$.

![Athlete 1 state comparisons](../results/figures/final_delivery/state_comparison.png)

**Figure 2.** Constrained scheduling reduces both fitness accumulation and fatigue; all curves are model outputs.

Daily-change restrictions alone retain over 97% of original terminal performance across investigated limits but barely reduce peak fatigue. Smoothing therefore does not replace an explicit fatigue restriction. FBSM is faster in seven of eight original cases; speed is not the main improvement. Full sensitivity results remain in the repository and are not a complete factorial study.

## 6. Preference and uncertainty results

### 6.1 Sampled Pareto frontiers

All 50 main LP runs are feasible, yielding 19/20 distinct nondominated samples. Two separate initial-fatigue conflict probes are correctly infeasible. Largest lexicographic primary-performance loss is approximately $1.00001\times10^{-7}$ a.u., below the verification tolerance.

![Sampled Pareto frontiers](../results/figures/final_delivery/pareto_frontiers.png)

**Figure 3.** Actual fatigue peaks versus terminal performance; stars denote equal-weight preference selections. These samples are not an exhaustive continuous frontier.

Athlete 1's balanced point gives performance 347.965 at peak fatigue 750.000 a.u.; the high-performance endpoint gives 636.246 at 1454.445. Athlete 2 gives 791.829 at 375.000 and 1460.891 at 764.373. Zero training gives zero fatigue and performance. The pure-performance endpoints can increase performance relative to moderate $J$-optimal schedules while decreasing original $J$, reflecting the changed objective.

### 6.2 Scenario robustness

**Table 4. Nominal and ±20% fatigue-time scenarios with fixed absolute caps.**

| Athlete/method | Nominal $J$ | Worst $J$ | Largest scenario fatigue | All feasible? |
| --- | ---: | ---: | ---: | --- |
| 1 nominal | 481.780 | 291.411 | 1724.609 | No |
| 1 robust | 447.979 | 304.880 | 1600.000 | Yes |
| 2 nominal | 1271.164 | 1151.431 | 903.137 | No |
| 2 robust | 1167.617 | 1074.474 | 800.000 | Yes |

Athlete 1 improves worst $J$ but sacrifices nominal $J$ and worst performance (412.509 to 404.050). Athlete 2 gains feasibility at objective/performance costs. Its infeasible nominal schedule is not a robust-feasible optimum. Single-scenario checks agree with nominal SLSQP; robust schedules closely match slow-recovery optima. Protection applies only to the tested model scenarios.

## 7. Rolling-horizon adaptation

Twenty-four fixed/adaptive trials cover no disturbance, missed, increased/reduced, multiple and conflicting-load cases. Twenty-two complete; no-disturbance replay agrees with the initial plan within $10^{-12}$ pp.

![Executed fixed and adaptive schedules](../results/figures/final_delivery/rolling_example.png)

**Figure 4.** Athlete 2 under identical missed-session rules; the marker denotes the exogenous event.

After a missed session, fixed/adaptive terminal performance is 1432.953/1429.201 a.u.; $J$ is 1269.870/1268.008. The fixed program causes one further violation on an undisturbed day; adaptation removes it at a small performance cost. All adaptive trials have zero new violations on undisturbed executed days. Whole-schedule feasibility may remain false because an exogenous event already violated a restriction.

Two adaptive day-6 overload cases stop before day 7: actual load 95 cannot transition to recovery load at most 20 under a 30 pp ramp limit. Competition-day performance and full-horizon $J$ are unavailable. A partial state must not be reported as a completed outcome. Replanning can repair future decisions but cannot undo past events. An increased-workload example yields a small gain, illustrating that recourse is not universally performance-improving.

## 8. AI-assisted optimization

The corrected schema keeps input fatigue caps separate from teacher-observed peaks. All 180 labels are valid. Test results use the untouched 27-scenario split.

**Table 5. Mean held-out schedule errors and independent full feasibility.**

| Method | MAE (pp) | RMSE (pp) | Fully feasible |
| --- | ---: | ---: | ---: |
| Raw Ridge | 6.026 | 10.046 | 0/27 |
| Raw MLP | 6.154 | 9.604 | 0/27 |
| MLP + LP repair | 5.011 | 8.452 | 27/27 |
| MLP + repair + SLSQP | 0.000009 | 0.000025 | 27/27 |

![Accuracy and end-to-end timing](../results/figures/final_delivery/ai_evidence.png)

**Figure 5.** Raw prediction accuracy does not imply feasibility. Final numerical optimization remains necessary.

Raw inference takes about 0.5 ms, but MLP violations reach 193.18 a.u. fatigue, 20.20 pp recovery and 58.85 pp ramp. Raw objective gaps are not valid feasible regret. Repair restores feasibility but loses approximately 43.31 $J$ units on average. Final SLSQP reduces maximum absolute teacher-objective difference to $2.15\times10^{-10}$.

Mean cold/warm end-to-end time falls from 0.1781 to 0.1551 seconds (12.96%). Warm execution is faster in 17/27 cases; mean iterations decrease from 18.26 to 13.93, with paired median speedup 1.118. These are local observations, not deployment guarantees. Generation costs 33.96 seconds, the pilot about 2.81 seconds and five candidate fits about 1.19 seconds. An optimistic break-even is roughly 1,650 similar queries, excluding validation/deployment overhead.

Eight separate out-of-distribution cases increase raw MLP MAE to 13.36 pp versus Ridge 8.64 pp; neither is feasible. Ridge has slightly lower in-distribution MAE while MLP has lower RMSE. Ridge warm starts were not benchmarked, so neural necessity is unproved. AI approximates an optimizer, not an athlete's physiology.

## 9. Dashboard, verification and healthcare discussion

The local Streamlit dashboard [4] exposes eight methods, configuration controls, state/load charts, feasibility diagnostics and CSV export. Analysis is explicitly triggered. Unsupported traditional horizons and AI schemas produce visible errors. Figure 6 shows the actual application.

![Actual local SLSQP dashboard](../results/figures/final_delivery/dashboard.png)

**Figure 6.** An executed moderate SLSQP analysis; displayed outputs are simulated, not medical recommendations.

The recorded combined regression evidence contains **286 passes and one strict expected failure**, with no unexpected failures, warnings or skips. The expected failure preserves the full-workbook continuous-reproduction discrepancy, not a failed constrained optimization. Analytical checks, cross-solver comparisons and independent feasibility/replay checks support mathematical and numerical validity. Corrected dataset/model hashes tie the AI results to schema-v2 inputs. New lightweight delivery checks are recorded separately.

From an OR perspective, explicit feasibility, preferences, scenario protection and recourse broaden the decisions that can be studied. In healthcare, this offers a potential structure for supervised exercise planning. Fatigue in arbitrary units is not a measured biomarker; enforcing a cap cannot establish injury prevention, safe intensity or clinical efficacy. Use would require governed longitudinal observations, parameter identification, validated restrictions, professional oversight and prospective assessment.

## 10. Limitations, conclusion and individual contributions

The study uses illustrative parameters, simulated outputs, hypothetical thresholds and simple disturbances. Source discrepancies prevent exact workbook reproduction. The frontier is sampled; robustness uses finite ordered scenarios; rolling failures need an external response policy. Synthetic ML data are small, fixed-seed and horizon-specific, with limited generalization. Timings exclude loading/interface costs. No WHOOP integration, personalized physiological estimation, clinical trial or production deployment was performed.

Future work should prioritize data-supported parameter estimation and uncertainty analysis. A stronger surrogate comparison should include Ridge/heuristic warm starts, multiple seeds, broader unseen domains and total amortized cost.

**Conclusion.** The verified daily model and original FBSM provide a defensible baseline. Constrained SLSQP adds explicit scheduling requirements and reveals their costs. Five extensions strengthen decision support while preserving distinctions between feasibility, source reproduction and physiological evidence. The result is a research prototype, not clinical validation.

**Table 6. Documented individual contributions.**

| Student | Technical contribution |
| --- | --- |
| Ahmed Hassan Bahr — 2210002 | Member 1: model/source analysis, data processing, shared simulator and integration. |
| Ahmed Attay Kamal — 1230011 | Member 2: traditional training, FBSM and analytical baseline verification. |
| Ali Mahmoud Ahmed — 1230338 | Member 3: constrained SLSQP, evaluation, comparative scenarios and research figures. |

Bonus work is reported as joint integration; no new individual ownership is inferred. Individual reports remain available for assessment. Team 4/reference/OCT approval is owner-confirmed; individual contributions are explicitly recorded rather than inferred from presentation duties.

## References and reproducibility

[1] Yang and Lin (2025). *Feasibility of Using Optimal Control Theory and Training-Performance Model to Design Optimal Training Programs for Athletes*. Computer Modeling in Engineering & Sciences, 143(3). DOI: [10.32604/cmes.2025.064459](https://doi.org/10.32604/cmes.2025.064459). Article licensed CC BY 4.0; original supplied with attribution.

[2] SciPy. *minimize(method='SLSQP')*, official documentation. [SLSQP API](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html).

[3] Scikit-learn. *MLPRegressor* and *Ridge*, official documentation. [MLPRegressor API](https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html), [Ridge API](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html).

[4] Streamlit. *App testing*, official documentation. [AppTest](https://docs.streamlit.io/develop/api-reference/app-testing).

[5] Yang and Lin. Supplementary material and simulation workbook linked from the [publisher article](https://www.techscience.com/CMES/v143n3/62812/html). Separate redistribution rights are unclear; delivery archives provide verified download instructions rather than copies. SHA-256 provenance is retained.

Repository: [github.com/bahr74/OR-Training-Optimization](https://github.com/bahr74/OR-Training-Optimization). Protected core: `v1.0-core` (`3f73f60`). Source includes core/bonus modules, tests, simulated AI data, saved models, tables, figures and manifests. Run from `Source_Code`; install `requirements-member1-lock.txt`, then `requirements-bonus.txt` under the core constraint. Launch `python -m streamlit run app.py`. Saved models require no retraining for inspection. The README gives tests, publisher-input bootstrap and optional reproduction commands.

Detailed derivations, source discrepancies and review questions remain in `docs/` and individual reports. The assignment requires a mini paper, Python code and approved main reference by 28 December 2026; all three are individually identifiable in this delivery. Regular follow-up is an assessment process; its historical attendance is not established by software tests.
