# Member 1 numerical investigation and validation

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

29 November 2026. All results below were executed locally using fixed workbook schedules. No optimal control was solved. Member 1 is technically complete under the finalization acceptance criteria. The continuous model is verified; exact workbook reproduction remains a documented scientific limitation rather than a correctness requirement.

## Candidate conventions and selection

Twelve hypotheses were compared: exact constant left/right holding, exact linear interpolation, Euler left/right, RK4 constant left/right and linear, daily exponential impulse left/right, and exact/RK4 linear interpolation with a one-sample look-ahead shift. The last two are diagnostic transformations, not unmodified source controls. The final load is repeated only to define the last shifted interval; original OCT endpoints are already constant by that interval. All experiments use the published athlete parameters and zero source initial states. There was no fitting of parameters or optimizers to reduce errors.

For interval `h`, Euler uses `(1-h/tau)*x+k*h*q`; the impulse hypothesis uses `exp(-h/tau)*x+k*h*q`; exact constant forcing uses `exp(-h/tau)*x+k*tau*(1-exp(-h/tau))*q`. Thus exponential decay alone does not make the impulse update an exact continuous integrator. RK4 splits each output interval once and samples the explicitly selected forcing at the interval endpoints and midpoint.

The shared implementation uses **exact continuous propagation**, with explicit left/right/linear forcing. Recommended future optimizer convention is left-held nodal loads on a grid including 0 and T; the final stored load has no interval effect. The source experiment's primary daily-load comparison uses explicit right holding to avoid treating the workbook's zero placeholder as the first training interval. The same scheme/settings must be used for both optimizers in any primary comparison. Member 2 must check its discrete adjoint and objective against that convention. Selection prioritizes correctness for the stated continuous model and absence of an arbitrary ODE step size; it is not a claim that the publisher used this scheme.

For constant holds, `integral w = sum(h*q)` and `integral w^2 = sum(h*q^2)` using the chosen interval endpoint. For linear forcing, `integral w = sum(h*(q0+q1)/2)` and `integral w^2 = sum(h*(q0^2+q0*q1+q1^2)/3)`. The squared integral is not the trapezoidal rule applied to squared nodal values. Metric implementation remains Member 3's responsibility; this file specifies the mathematical conventions.

## Error definitions and tolerances

MAE is the mean absolute pointwise error, RMSE the square root of mean squared error, maximum error the largest absolute pointwise error, and terminal error is signed `computed(T)-reference(T)`. Every available reference field is checked over all 129 nodes. Missing reference states are excluded, not filled. Units are a.u.; metrics describe simulations.

Analytical-state tests use `atol=1e-9` a.u., `rtol=0`, covering outputs of order thousands. This allows ordinary double-precision accumulation and remains about twelve orders below the state scale. Independent DOP853 comparisons use rtol 1e-11 and atol 1e-9, with the reference integrated at rtol/atol 1e-12. Exact discrete source comparisons and identity audits use 1e-8 a.u., about one part in 1e11 at the largest states, accommodating stored decimal precision. These thresholds do not cover the observed source inconsistencies. No relaxed whole-workbook reproduction tolerance is accepted. A strict expected-failure test at 1e-8 a.u. exposes the remaining continuous-source mismatch.

Published integer alpha/beta entries are compared using half a displayed unit; efficiency uses half a unit in its last displayed decimal place. These display tests assess rounding compatibility, not scientific accuracy or clinical relevance. Source bound residuals are reported without approving a solver feasibility threshold. Member 2/3 stopping and feasibility tolerances remain their explicit pending decisions.

## Actual verification

Automated suite: **62 passed, 1 strict expected failure, 0 ordinary failures/errors, 0 ordinary skips**. The expected failure is full continuous OCT-source trajectory agreement; it is an unresolved research check, not a skipped numerical test. The initial test run had one temporary-directory permission error, corrected by repository-local pytest scratch configuration; tests were rerun successfully. Evidence: `results/tables/member_1/pytest_summary.txt` and `pytest_results.xml`.

Zero forcing and zero states remain exactly zero. Zero-load decay and constant forcing for both athletes agree with independent closed forms within 9.1e-13 a.u. on the executed daily experiments. Constant load 50 gives terminal performance 242.532732 (Athlete 1) and 978.957300 (Athlete 2). With initial fitness 500, fatigue 300 and intercept 10, zero-load recovery gives 12.987183 and 17.014233 respectively. Alternating blocks and independent nonuniform-grid controls also execute without modifying source data. The full experiment table includes all eight verification schedules.

Affine-control refinement over 16 days (`w=10+2*t`) separates integration and representation error. For Athlete 1, Euler-left maximum performance error decreases from 3.570600 at h=1 to 0.220136 at h=1/16. RK4-linear decreases from 6.0752e-5 to 8.5436e-10. Exact-linear remains within about 1e-12. Exact-left decreases from 4.615063 to 0.278739 as its held-control representation approaches the same smooth forcing. Both athletes and all grids are recorded in `grid_refinement.csv`. The public API implements exact propagation only; diagnostic methods are confined to the analysis script.

## Fixed-workbook performance comparisons

The following table shows representative conventions for every sheet that provides performance; complete metrics for all 12 methods and all available states are in `numerical_method_errors.csv` (504 records).

| scenario_id | method | mae | rmse | max_abs_error | terminal_error |
| --- | --- | --- | --- | --- | --- |
| athlete_1_traditional | exact_right | 55.3546416 | 57.2932062 | 139.058756 | 139.058756 |
| athlete_1_traditional | impulse_right | 3.12537293 | 15.4064584 | 111.402973 | 111.402973 |
| athlete_1_traditional | exact_linear_next | 56.4617814 | 59.1384795 | 152.007011 | 152.007011 |
| athlete_1_oct_lb0 | exact_right | 4.99340913 | 8.35783662 | 43.2528576 | -0.297892132 |
| athlete_1_oct_lb0 | impulse_right | 38.4402659 | 45.7634528 | 90.1544736 | -1.56325954 |
| athlete_1_oct_lb0 | exact_linear_next | 0.00602403465 | 0.00858243475 | 0.0265558532 | 0.0265558532 |
| athlete_1_oct_lb20 | exact_right | 4.59115784 | 7.20996828 | 35.4710551 | -0.187338319 |
| athlete_1_oct_lb20 | impulse_right | 38.8752098 | 45.3820068 | 87.8877307 | -11.4180311 |
| athlete_1_oct_lb20 | exact_linear_next | 0.00142575233 | 0.00196678947 | 0.00605109437 | 0.00605109437 |
| athlete_1_oct_lb40 | exact_right | 3.76533765 | 5.84240509 | 29.1701815 | -0.151773334 |
| athlete_1_oct_lb40 | impulse_right | 41.0143935 | 45.2665654 | 81.3869911 | -21.4863722 |
| athlete_1_oct_lb40 | exact_linear_next | 0.00138399612 | 0.00191464408 | 0.00539375569 | 0.00539375569 |
| athlete_1_oct_a0p0001 | exact_right | 4.96760908 | 8.23469831 | 46.7912513 | -0.530604385 |
| athlete_1_oct_a0p0001 | impulse_right | 47.8463899 | 51.8158273 | 97.59733 | -2.16188889 |
| athlete_1_oct_a0p0001 | exact_linear_next | 0.0090798162 | 0.0109400106 | 0.028085189 | 0.028085189 |
| athlete_1_oct_a0p001 | exact_right | 3.66735218 | 7.74375622 | 32.5752508 | -0.217688402 |
| athlete_1_oct_a0p001 | impulse_right | 23.329845 | 32.7136107 | 72.5218033 | -1.13081696 |
| athlete_1_oct_a0p001 | exact_linear_next | 0.00330264388 | 0.00565172767 | 0.0195113217 | 0.0195113217 |
| athlete_1_traditional_table2 | exact_right | 55.3546416 | 57.2932062 | 139.058756 | 139.058756 |
| athlete_1_traditional_table2 | impulse_right | 3.12537293 | 15.4064584 | 111.402973 | 111.402973 |
| athlete_1_traditional_table2 | exact_linear_next | 56.4617814 | 59.1384795 | 152.007011 | 152.007011 |
| athlete_2_traditional | exact_right | 60.8776194 | 61.7989238 | 78.403798 | 54.1822863 |
| athlete_2_traditional | impulse_right | 1.88876991 | 8.52495534 | 53.0948479 | 43.7788887 |
| athlete_2_traditional | exact_linear_next | 61.3089875 | 62.2670671 | 78.403798 | 48.5208529 |
| athlete_2_oct_lb0 | exact_right | 6.37065073 | 8.82798878 | 45.7867745 | -0.168269252 |
| athlete_2_oct_lb0 | impulse_right | 56.6975472 | 60.6335194 | 100.683743 | -4.21100156 |
| athlete_2_oct_lb0 | exact_linear_next | 0.0316859869 | 0.0380536004 | 0.0627377948 | 0.0627377948 |
| athlete_2_oct_lb20 | exact_right | 6.2473423 | 8.31559882 | 36.9886725 | -0.454969974 |
| athlete_2_oct_lb20 | impulse_right | 56.7928955 | 60.5814669 | 91.8868955 | -14.6228061 |
| athlete_2_oct_lb20 | exact_linear_next | 0.0078139265 | 0.00934290838 | 0.0150672983 | 0.0150672983 |
| athlete_2_oct_lb40 | exact_right | 4.93165001 | 6.82553964 | 27.9637157 | -0.535225918 |
| athlete_2_oct_lb40 | impulse_right | 56.2657749 | 59.3476274 | 82.9865651 | -24.7837394 |
| athlete_2_oct_lb40 | exact_linear_next | 0.00813171405 | 0.00948537234 | 0.0149472503 | 0.0149472503 |
| athlete_1_oct_lb0_table_s2 | exact_right | 4.99340913 | 8.35783662 | 43.2528576 | -0.297892132 |
| athlete_1_oct_lb0_table_s2 | impulse_right | 38.4402659 | 45.7634528 | 90.1544736 | -1.56325954 |
| athlete_1_oct_lb0_table_s2 | exact_linear_next | 0.00602403465 | 0.00858243475 | 0.0265558532 | 0.0265558532 |
| athlete_1_extra_no_oct_1 | exact_right | 52.9451236 | 53.7657323 | 61.5934945 | 51.6335769 |
| athlete_1_extra_no_oct_1 | impulse_right | 8.40650547e-13 | 1.03917019e-12 | 2.55795385e-12 | -2.16004992e-12 |
| athlete_1_extra_no_oct_1 | exact_linear_next | 52.9451236 | 53.7657323 | 61.5934945 | 51.6335769 |
| athlete_1_extra_no_oct_2 | exact_right | 27.9008557 | 33.054971 | 55.7066091 | -0.492129464 |
| athlete_1_extra_no_oct_2 | impulse_right | 4.20060197e-13 | 5.65519383e-13 | 1.53477231e-12 | -5.68434189e-13 |
| athlete_1_extra_no_oct_2 | exact_linear_next | 30.0246676 | 36.5130067 | 64.3732257 | -2.19644784 |
| athlete_1_extra_no_oct_3 | exact_right | 39.9977889 | 41.6209246 | 54.695009 | 24.1673364 |
| athlete_1_extra_no_oct_3 | impulse_right | 0.00775193798 | 0.0880450906 | 1 | -1 |
| athlete_1_extra_no_oct_3 | exact_linear_next | 40.9921362 | 42.9605741 | 58.8582225 | 23.3151772 |
| athlete_1_extra_no_oct_4 | exact_right | 46.8900214 | 48.6874404 | 59.1762802 | 26.7027659 |
| athlete_1_extra_no_oct_4 | impulse_right | 6.46745362e-13 | 8.34612807e-13 | 2.04636308e-12 | -9.09494702e-13 |
| athlete_1_extra_no_oct_4 | exact_linear_next | 48.4064377 | 50.5900917 | 63.4924602 | 27.1563598 |


## Discrepancies and numerical evidence

1. **Day zero:** all 21 sheets store a zero load at time zero, even when the nominal minimum is 20 or 40. These values remain unchanged. With right-held interval loads, index zero is an unused placeholder. This does not prove that the publisher used right holding.
2. **Bound deviations:** Sheets 3/15 reach approximately 19.99984741, and Sheets 4/16 approximately 39.99969482. Maximum below-bound discrepancies after day zero are about 0.00015259 and 0.00030518 percentage points. There are no upper-bound excesses. No clipping was performed. These are source diagnostics, not accepted optimizer feasibility tolerances.
3. **Performance identity:** in 12 of the 13 full-state sheets, maximum `abs(p-f+u)` is below `1.1e-11` a.u. Sheet 20 has exactly one exception: B132 (day 128) is 476.371405046751, one unit above `fitness-fatigue` (475.37140504675). Its other rows satisfy the identity within roundoff. The one-unit residual is preserved.
4. **Traditional schedules:** Sheets 1/13 start with day-one fitness/fatigue 100/200. This agrees with a right-applied daily impulse recurrence, but not exact continuous constant-load integration. For days 1-120 their states agree with the impulse model to roundoff. The workbook's last eight loads are `[85,75,60,50,40,30,25,25]`; the paper's linear taper gives `[91.25,82.5,73.75,65,56.25,47.5,38.75,30]`. The fatigue-implied impulse loads follow the paper taper to roundoff. Fitness-implied loads agree through day 125, then diverge in the last three days, differently for each athlete. Thus replacing workbook loads by the paper taper cannot explain all traditional states. Sheet 12 repeats the performance/load columns of Sheet 1. See the row-level implied-load table.
5. **Extra no-OCT cases:** fitness and fatigue in Sheets 18-21 match `x_i=exp(-1/tau)*x_(i-1)+k*w_i` with errors below `8e-12` a.u. Their performance also matches except the Sheet 20 terminal identity anomaly. This recurrence is a discrete impulse-response model, not exact propagation of constant continuous forcing.
6. **OCT cases:** a deliberately labeled hypothesis shifts nodal controls to `[w1,w2,...,w128,w128]`, then uses linear interpolation on the unchanged time grid. It reduces performance errors substantially: Sheet 2 RMSE is about 0.00858244 rather than 8.35784 a.u. for continuous right holding; Sheet 14 RMSE is about 0.0380536 rather than 8.82799. The maximum state errors remain about 0.07213 and 0.08799 a.u. respectively. RK4 on the same shifted interpolation leaves similar residuals. Neither hypothesis establishes the publisher's exact internal method. No control shift is applied silently by the public API.
7. **Cumulative load:** right interval sums equal ordinary daily sums here because spacing is one day and day-zero load is zero. These explain integer beta entries to display precision except the four positive-minimum cases. For those four, daily sum **plus nominal minimum** rounds to the published beta: this is compatible with counting a nonzero initial load in the table, but differs from the stored day-zero value. It is a hypothesis, not a data correction or proof. Left sums and trapezoidal integration generally do not explain the tables. Cases whose terminal load is zero cannot distinguish these conventions by totals alone.
8. **Published tables:** Table S2 gives performance 527 for No. 2, but Sheet 19 ends at 524.083295957833. The difference exceeds integer rounding. Several efficiency coefficients also fail display-precision agreement with the workbook's terminal performance divided by its daily sum (Sheets 4,15,16,19,20). Published rounded alpha/beta ratios and the plus-minimum hypothesis explain some but not all differences. All published numbers and differences are retained in `results/tables/member_1/published_table_comparison.csv`.

These findings provide evidence about conventions and inconsistencies; they do not establish author intent, clinical effectiveness or exact reproduction of all results.

## Reproducibility and limits

Run `.venv\Scripts\python -m scripts.member_1_analysis` from the repository root, then `.venv\Scripts\python -m pytest`. Exact versions, source hashes, method labels and settings are saved in `results/tables/member_1/run_manifest.json`; a local environment lock is provided. Twenty-one source-scenario figures and eight verification figures are saved under `results/figures/member_1/`. Source-specific implied loads are diagnostic inverse calculations, never replacements for original loads. Residuals can suggest indexing or preprocessing, but cannot uniquely recover unpublished source code. Traditional-state inconsistencies, Table S2 discrepancies and residual OCT differences prevent declaring full source reproduction complete.


Portable test evidence and publication checks: `.venv\Scripts\python -m scripts.member_1_checks`. Raw local logs remain under ignored `tmp/member_1_review/`; published evidence uses relative paths. To run only correctness/data checks, use `.venv\Scripts\python -m pytest -m "not source_reproduction"`. The full suite retains the strict expected reproduction failure.
