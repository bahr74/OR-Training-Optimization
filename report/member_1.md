# Member 1 contribution: model, supplementary data and numerical validation

Final integration note, 4 December 2026: the contribution below retains its
original 29 November scope and evidence. All three members' technical work is
now implemented and integrated; references to later members' future work are
historical. Current validation and unresolved academic decisions are recorded
in `docs/FINAL_VALIDATION.md`.

**Project:** Optimal Training Load and Fatigue Management Using Optimal Control Theory  
**Contribution date:** 29 November 2026  
**Status:** Finalized Member 1 technical contribution, ready for team handoff. The continuous model is independently verified. Quantified published-result reproduction limitations are accepted under the project's technical criteria; exact workbook agreement is not claimed. Instructor approval of the reference, healthcare-topic eligibility and the individual/team assessment arrangement have not been evidenced. This contribution is not a claim of an approved academic submission.

## Introduction and research question

Training planning involves decisions over time: a large load can increase modeled fitness while also increasing modeled fatigue. The resulting competition-day performance depends on both effects and their different decay rates. Yang and Lin (2025) formulate this scheduling problem using Optimal Control Theory (OCT) and a Fitness-Fatigue training-performance model. Their numerical optimization algorithm is the Forward-Backward Sweep Method (FBSM). The mathematical model, optimization framework and numerical algorithm are distinct parts of the study.

Member 1 investigates the question: **Can a simple, source-grounded continuous-model simulator be verified independently and used to explain the published daily trajectories without concealing numerical or source inconsistencies?** The objectives are to verify equations and parameters, audit all supplementary sheets, investigate the continuous-to-daily relationship, implement a reliable shared simulator and provide reproducible evidence for later optimization work. Member 2 owns baseline/FBSM implementation; Member 3 owns the eventual approved improvement and comparative evaluation. No new optimization results are presented here.

## Mathematical formulation

The decision variable is training load `w(t)`, expressed in percentage points of a conceptual maximum daily tolerable load. Time is measured in days and competition occurs at `T=128`. Fitness `f(t)` is the overall positive contribution of training to performance, while fatigue `u(t)` is its overall negative contribution. These quantities are conceptual model states, not direct physiological measurements.

The source problem maximizes

```text
J(w) = f(T) - u(T) - A * integral_0^T w(t)^2 dt
```

subject to

```text
f'(t) = -f(t)/tau1 + k1*w(t),  f(0)=0,
u'(t) = -u(t)/tau2 + k2*w(t),  u(0)=0,
M1 <= w(t) <= M2,
p(t) = p(0)+f(t)-u(t),        p(0)=0.
```

These are paper Eqs. (4)-(8), printed pp. 2770-2771, and supplementary Eqs. (S5)-(S9). Positive time constants control the rate of natural decay; positive gains control the response to load. The source uses arbitrary units for fitness, fatigue and performance, days for the time constants, and describes the gains as dimensionless. The normalized gain values are retained as reported. A physically dimensioned interpretation would require gain units converting percentage points to arbitrary units per day; the paper does not provide an independent calibration of those units. The dimensional interpretation of `A` would be arbitrary units per squared percentage point per day, but this unit is not explicitly reported in the paper.

The objective rewards terminal fitness and penalizes terminal fatigue and the **integral of squared load**. The published efficiency coefficient instead divides terminal performance by **unsquared** cumulative load. These quantities must not be interchanged. For fixed parameters, initial state and bounds, `A>0` determines the tradeoff between modeled terminal response and effort. It is not an estimated injury-risk coefficient.

| Parameter | Athlete 1 | Athlete 2 |
| --- | ---: | ---: |
| Fitness time constant `tau1` (days) | 25 | 30 |
| Fatigue time constant `tau2` (days) | 10 | 5 |
| Fitness gain `k1` | 1 | 1 |
| Fatigue gain `k2` | 2 | 2 |
| Source initial fitness/fatigue/performance | 0/0/0 | 0/0/0 |
| Horizon (days) | 128 | 128 |
| Main OCT penalty `A` | 0.0003 | 0.0003 |
| Main OCT load bounds (%) | 0-100, 20-100, 40-100 | Same |

Parameter provenance is paper Section 2.3, pp. 2772-2773, and supplement Section 3. These are illustrative parameter sets representing two response patterns, not measurements or calibration performed by this project. Figures 5-9 investigate `A=1,0.1,0.01,0.0001,0.001`; Table 2 gives the last two bounded scenarios. The prescribed no-OCT comparison uses a separate schedule: 100 for the first 120 days followed by a taper described as ending at 30. Its workbook values differ, as discussed below.

For Member 2, paper Eqs. (9)-(12) specify the Hamiltonian and adjoint equations. The adjoints are `lambda1=exp((t-T)/tau1)` and `lambda2=-exp((t-T)/tau2)` (supplement S22). The bounded analytical control is

```text
w*(t) = max(M1, min((k1*exp((t-T)/tau1)
                    - k2*exp((t-T)/tau2))/(2*A), M2)).
```

This is supplementary Eq. (S25); its native OMML fraction, exponential and nested min/max structure were inspected directly. It is documented as a future baseline validation dependency. Member 1 did not implement this control generator or solve FBSM.

## Dataset and preprocessing

The workbook was extracted from the publisher's supplementary archive and retained under its original filename. Its 21 sheets contain 129 samples each, from day 0 to day 128, for a total of **2,709 observations**. Row 1 describes the source scenario, row 3 contains headers and rows 4-132 contain numeric trajectories. The sheet descriptions associate the data with the main figures and tables and supplementary Figures S1-S8 and Tables S1-S2. The data are simulated outputs, not real-athlete observations.

Thirteen sheets provide fitness, fatigue, performance and training load. Sheets 5-9 provide training load only; Sheets 10-12 provide performance and load. The reader preserves unavailable states as missing. No within-sheet duplicate times or complete observations were found, and populated trajectory fields have no missing entries. Some sheets deliberately repeat the same trajectories for different figure/table associations. These are retained under distinct stable scenario identifiers.

Preprocessing changes column names only, preserves numeric values and exports source workbook, sheet, row and cell-range provenance. Original header strings and descriptions are retained in the scenario catalog. No clipping, imputation, smoothing, fitted parameter changes or correction of source errors is performed. A 17-significant-digit CSV export supports exact float round trips. Formula-bearing trajectory cells would be rejected rather than read from potentially stale caches. SHA-256 checks before and after processing match the pre-implementation source fingerprints for the statement, paper, supplement, archive and workbook.

The complete sheet audit is available in [the data inventory](../docs/DATA_INVENTORY.md), with machine-readable detail in [the sheet table](../results/tables/member_1/sheet_inventory.csv). The normalized source data and catalog are under `data/processed/member_1/`.

## Numerical simulation methodology

Using an integrating factor, either source state `x` has solution

```text
x(t) = exp(-(t-t0)/tau)*x0
       + k*integral_t0^t exp(-(t-s)/tau)*w(s) ds.
```

This expression is derived here from the source differential equations. Constant forcing `q` gives `x(t)=x0*exp(-(t-t0)/tau)+k*q*tau*(1-exp(-(t-t0)/tau))`. Exact interval propagation follows directly. Linear forcing is integrated analytically as well. Stable exponential expressions and small-interval series avoid cancellation. Mathematical details and source equation mapping are given in [the model notes](../docs/MODEL_MATHEMATICS.md).

The pure function `simulate(time, training_load, parameters, initial_state, numerical_settings)` accepts explicit parameters, initial states, nodal controls and unit declarations. It validates dimensions, finite real values, positive parameters, time ordering and the overall 0-100 percent scale. It returns time, training load, fitness, fatigue and performance arrays, plus reproducibility metadata. Source scenarios use zero initial states. General nonzero states use an explicit additive performance intercept, so initial performance is intercept plus initial fitness minus initial fatigue.

The primary team configuration uses **exact continuous propagation with left-held loads on the daily 0..128 grid**, 129 nodes and 128 effective intervals, and zero initial fitness/fatigue/offset. Copy the last effective load to the unused terminal bookkeeping node. The one-day grid matches the source reporting scale; optimizer grid convergence still requires Member 2 verification. Right hold and linear interpolation remain explicitly labeled diagnostic or sensitivity alternatives. Left-held control is recommended for future optimization, with only N-1 effective interval controls. Right-held daily source loads are used for the primary workbook comparison because the stored day-zero zero then acts as an unused placeholder. Both choices remain visible. The simulator does not silently shift load samples or imitate a discrete source recurrence.

Twelve candidate conventions were investigated: exact left/right holds and linear interpolation; forward Euler left/right; RK4 left/right and linear; exponential daily impulses left/right; and exact/RK4 linear interpolation after an explicit one-sample control shift. Candidate methods are diagnostics in the analysis script, not additional optimizer implementations. MAE, RMSE, maximum absolute error and signed terminal error were calculated for each available reference variable. The resulting table contains **504 comparison records**.

## Verification results

Zero-load/zero-state output remains zero. Independent exponential-decay and constant-load solutions agree with the executed daily simulator experiments within approximately **9.1e-13 a.u.** for both parameter sets. Tests use a justified `1e-9` absolute tolerance on state magnitudes of order thousands. Independent high-accuracy DOP853 integration also checks nonuniform grids and all supported control modes. Tests cover the performance identity, invalid inputs, missing settings, unit declarations, endpoint conventions, nonmutation of inputs, tiny intervals, parsing, scenario mapping, missing fields, source values and processed-data round trips.

| Verification schedule | Athlete 1 terminal performance | Athlete 2 terminal performance |
| --- | ---: | ---: |
| Zero load, zero initial states | 0 | 0 |
| Zero-load recovery: fitness 500, fatigue 300, intercept 10 | 12.987183 | 17.014233 |
| Constant load 50, zero initial states | 242.532732 | 978.957300 |
| Alternating 20/80 blocks, zero initial states | 132.839297 | 897.366668 |

These are newly executed model experiments, not source-reported athlete outcomes. [The verification table](../results/tables/member_1/verification_experiments.csv) retains full values.

For affine forcing `w=10+2*t` over 16 days, Athlete 1 Euler-left maximum performance error falls from 3.570600 at a one-day step to 0.220136 at a 1/16-day step. RK4-linear falls from approximately `6.0752e-5` to `8.5436e-10`. Exact-linear remains within approximately `1e-12`. Exact-left converges as its piecewise-constant representation approaches the affine forcing, demonstrating that forcing representation error must be distinguished from state integration error. Both parameter sets and all resolutions are in [the refinement table](../results/tables/member_1/grid_refinement.csv).

The final automated execution reports **62 passed, 1 strict expected failure, zero ordinary failures/errors and zero ordinary skips**. The expected failure is exact continuous reproduction of the OCT reference trajectory. It is intentionally exposed at `1e-8` a.u.; no relaxed reproduction threshold was selected to make it pass. An earlier temporary-directory permission error was corrected using repository-local pytest scratch files. [The test evidence](../results/tables/member_1/pytest_summary.txt) records the successful rerun.

## Published-trajectory comparisons and discrepancies

Using stored optimized schedules as fixed inputs is simulator validation, not independent optimization. The results show substantial evidence of inconsistent source numerical conventions.

| Published schedule | Continuous exact right-hold performance RMSE | Shifted-linear diagnostic RMSE |
| --- | ---: | ---: |
| Athlete 1, lower bound 0 | 8.357837 | 0.00858244 |
| Athlete 1, lower bound 20 | 7.209968 | 0.00196679 |
| Athlete 1, lower bound 40 | 5.842405 | 0.00191464 |
| Athlete 2, lower bound 0 | 8.827989 | 0.03805360 |
| Athlete 2, lower bound 20 | 8.315599 | 0.00934291 |
| Athlete 2, lower bound 40 | 6.825540 | 0.00948537 |

The shifted diagnostic uses `[w1,w2,...,w128,w128]` as a new nodal control and linearly interpolates it. It greatly reduces errors, but residual fitness/fatigue errors remain. RK4 under the same shift produces similar residuals. This supports an indexing/interpolation hypothesis, not a unique identification of unpublished code.

For the four extra no-OCT scenarios, a discrete daily impulse model reproduces fitness/fatigue below `8e-12` a.u. A daily impulse update adds `k*w_i` after exponential decay; exact continuous constant forcing instead adds `k*tau*(1-exp(-1/tau))*w_i`. These are mathematically different models. All performance values in those sheets follow their state difference except Sheet 20's terminal value, which is one unit too high.

The traditional scenarios show a further inconsistency. Day-one states are 100 and 200, consistent with a daily impulse. Fatigue in their final eight days is consistent with the paper's taper ending at 30, while stored loads end at 25 and have different intermediate values. Fitness agrees with the paper-based impulse forcing through day 125 but diverges in the final three days. The state-implied loads disagree with one another, so a single corrected load sequence cannot explain both states under that recurrence. Original values are retained.

All sheets store zero day-zero load, even under positive minimum bounds. Small later below-bound deviations are approximately `1.5259e-4` and `3.0518e-4` percentage points for minimum 20 and 40. No upper-bound excess was found. These observations are not used as an automatic optimizer tolerance.

Daily sums explain most published cumulative-load values to their integer display precision. The four positive-minimum cases differ by approximately their nominal minimum. Adding that minimum to the stored daily sum gives a value that rounds to the published total, consistent with a possible nonzero initial load being counted in the table. This hypothesis conflicts with the stored zero placeholder and remains unverified. Trapezoidal integration does not generally explain the tables. With one-day spacing and day-zero zero, a right interval integral equals the daily sum, so those two conventions cannot be distinguished by these totals alone.

Table S2 reports 527 for extra no-OCT No. 2, whereas Sheet 19 ends at 524.083295957833. This exceeds rounding error. Several source efficiencies also disagree with ratios formed from workbook values and daily sums. Published alpha/beta values, all tested load conventions and rounding diagnostics are preserved in [the published-table comparison](../results/tables/member_1/published_table_comparison.csv). Unresolved discrepancies are reported rather than repaired or hidden.

## Figures and reproducibility

The executed analysis produces **29 figures**: 21 source-scenario comparisons and eight independent verification schedules. Source comparisons show load, fitness, fatigue, performance and numerical residuals; missing reference states are explicitly unavailable. Figures distinguish published simulations, continuous simulations and diagnostic hypotheses.

![Athlete 1 source OCT schedule and simulator comparisons](../results/figures/member_1/athlete_1_oct_lb0.png)

![Athlete 1 constant-load mathematical verification](../results/figures/member_1/athlete_1_verification_constant50.png)

These two figures are the recommended main-report selection. The verification-results table and six-scenario performance-error table above provide the main numerical evidence. The complete published-table discrepancy audit, grid refinement, traditional taper comparison, recovery examples and isolated identity anomaly remain supplementary material; no unique validation evidence was removed.

From the repository root, run `.venv\Scripts\python -m scripts.member_1_analysis` and `.venv\Scripts\python -m pytest`. [The run manifest](../results/tables/member_1/run_manifest.json) contains actual package versions, source fingerprints, settings and scope; `requirements-member1-lock.txt` records the installed environment. No global Python packages were modified. The source data, generated tables and named figures support review without rerunning optimization.

## Operations Research and healthcare relevance

The work supports an OR scheduling problem with dynamic state constraints and a terminal reward/effort tradeoff. A verified shared state transition makes later baseline and improved controls comparable and prevents each optimizer from using a different model unintentionally. Source auditing also shows why a visually similar curve is insufficient evidence of numerical reproduction.

Fatigue and recovery management can motivate a preventive-health discussion, but this study does not establish a healthcare service outcome. There are no patients, measured fatigue markers, injuries or clinical efficacy observations in the dataset. The model uses constant coefficients and linear responses and does not represent physiological adaptation or individual mechanisms. Yang and Lin themselves identify model simplification and the need for experiments as limitations (paper pp. 2779-2780). Healthcare eligibility for the course requires instructor confirmation.

## Contribution, limitations and remaining work

Member 1's executed contribution consists of equation verification, full source-data audit, provenance-preserving preprocessing, the shared simulator, independent mathematical verification, fixed-schedule experiments, diagnostic numerical comparisons and technical handoff. The finalized report contribution and evidence belong to Member 1; repository roles do not establish completion of other members' individual assessment.

Member 1 is technically complete: the continuous simulator, data pipeline, API and mathematical verification satisfy the finalization acceptance criteria. Traditional trajectories remain inconsistent and the exact OCT numerical convention remains unidentified; these are quantified reproduction limitations, not evidence of an incorrect continuous implementation. Resolving those details may require publisher code or author clarification. No FBSM solver, improved optimizer or final optimization comparison is claimed. Remaining decisions include academic eligibility/approval, the final team improvement, optimizer-specific stopping/evaluation choices and approved team comparison settings. The user has explicitly accepted the documented reproduction limitations for Member 1 technical completion.

## References

1. Yang, Y., and Lin, C. (2025). Feasibility of Using Optimal Control Theory and Training-Performance Model to Design Optimal Training Programs for Athletes. *Computer Modeling in Engineering & Sciences*, 143(3), 2767-2783. https://doi.org/10.32604/cmes.2025.064459. Primary equations and scientific context; locally preserved main PDF.
2. Yang and Lin (2025), official *Supplementary material.docx*, Sections 1-4, Eqs. (S5)-(S25), Tables S1-S2; and *Supplementary data.xlsx*, Sheets 1-21. Publisher-linked archive and hashes are recorded in `references/SOURCES.md`. These are supplements to reference 1, not independent empirical studies.
3. Course statement, *OR Final Project.pdf*, pp. 1-2, user-provided. Source of individual assessment, pre-implementation reference approval, healthcare scope and 28 December 2026 deadline.


Historical Member 1-only handoff gate (asserts the former member-1-model branch; use docs/REPRODUCIBILITY.md for current final integration checks): `.venv\Scripts\python -m scripts.member_1_checks`. Raw local logs remain under ignored `tmp/member_1_review/`; published evidence uses relative paths. To run only correctness/data checks, use `.venv\Scripts\python -m pytest -m "not source_reproduction"`. The full suite retains the strict expected reproduction failure.
