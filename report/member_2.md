# Original training baseline and FBSM optimization

## Aim and scope

Yang and Lin (2025) model training as a bounded, time-dependent decision that trades terminal performance against accumulated training effort. Their original method combines a fitness-fatigue model, an optimal-control formulation, and a Forward-Backward Sweep Method (FBSM). These are distinct components: the model describes the states, the objective defines the optimization problem, and FBSM is a numerical method for solving it.

This section implements the paper's prescribed no-optimal-control (no-OCT) training program and an original-scenario FBSM baseline using the shared simulator. It reports locally computed results separately from values published in the article and supplementary workbook. The discrete implementation is consistent with the shared model and its left-held daily controls; it is not asserted to reproduce the publisher's undocumented internal discretization.

## Model and numerical method

Let \(w(t)\) denote training load in percentage points, \(f(t)\) fitness, and \(u(t)\) fatigue. The model and objective follow Yang and Lin (2025, Eqs. 3-12):

```text
df/dt = -f/tau1 + k1*w,       f(0) = 0
du/dt = -u/tau2 + k2*w,       u(0) = 0
p(t)  = f(t) - u(t),          p(0) = 0

maximize J = f(T) - u(T) - A * integral_0^T w(t)^2 dt
subject to M1 <= w(t) <= M2
```

The two parameter sets, \(T=128\) days, the primary penalty \(A=0.0003\), and the original load bounds are those in the paper and its supplementary scenarios. The shared parameter provenance and units are documented in the model section of this report and in the project mathematics notes. Fitness, fatigue, and performance are arbitrary model units; they are not measured physiological quantities.

### No-OCT schedule

The paper's comparator prescribes load 100 for the first 120 daily intervals, followed by an eight-interval linear taper to 30. On the shared daily grid, interval loads are therefore 100 for intervals 0-119 and 91.25, 82.5, 73.75, 65, 56.25, 47.5, 38.75, and 30 for intervals 120-127. The value stored at the terminal day-128 node repeats the last interval load and has no effect on state propagation or the objective. This schedule is evaluated with the shared exact simulator, not replaced by the workbook's different load series.

### Discrete FBSM

The primary grid contains 129 nodes from day 0 to day 128 and 128 effective controls. Each control \(w_i\) is held constant on \([t_i,t_{i+1})\), with interval width \(h_i=t_{i+1}-t_i\). For either state \(x\), with corresponding time constant \(\tau_x\) and gain \(k_x\), exact propagation is

```text
d_x,i = exp(-h_i / tau_x)
b_x,i = k_x * tau_x * (1 - d_x,i)
x_(i+1) = d_x,i * x_i + b_x,i * w_i
```

The discrete objective uses the exact interval integral for this control representation:

```text
J = f_N - u_N - A * sum_i(h_i * w_i^2)
```

The backward sweep is the discrete adjoint of the exact state transition:

```text
lambda_f,N = 1,       lambda_u,N = -1
lambda_f,i = d_f,i * lambda_f,i+1
lambda_u,i = d_u,i * lambda_u,i+1
```

Maximizing the discrete objective with respect to each interval control gives the projected update

```text
w_i_candidate = clip(
    (b_f,i * lambda_f,i+1 + b_u,i * lambda_u,i+1) / (2 * A * h_i),
    M1, M2
)
```

This discrete update is distinguished from the continuous analytical control in supplementary Eqs. (S22)-(S25). The latter is used as an independent comparison at interval midpoints; the exact discrete analytical optimum is used to verify the daily FBSM controls.

All scenarios start with zero fitness, fatigue, and performance offset. FBSM options are explicit: initial interval control 50%, relaxation factor \(\rho=0.5\), absolute tolerance \(10^{-6}\), and a maximum of 500 iterations. Each sweep relaxes the projected candidate using \(w_i^{(k+1)}=\rho w_{i,\mathrm{candidate}}^{(k)}+(1-\rho)w_i^{(k)}\). Convergence is declared when the maximum absolute value of the fixed-point control residual and successive state and adjoint changes is below the tolerance. This stopping norm combines variables with different scales, so the tolerance is algorithm-specific rather than dimensionless or directly comparable with a source-reported threshold. A run that reaches the iteration limit retains its last iterate and reports nonconvergence. The terminal stored control copies the final effective interval control rather than introducing a null decision variable.

## Results

All eight daily FBSM scenarios converged in 31-32 iterations. The maximum absolute control difference from the independently derived exact discrete optimum was \(4.66\times10^{-8}\) percentage points; the maximum measured bound violation was zero. In the table, \(\alpha\) denotes terminal performance \(p(T)\), \(\beta\) is unsquared cumulative load, and \(\eta=\alpha/\beta\) is training efficiency. The penalized squared-load integral in the objective is not the same quantity as \(\beta\).

| Athlete | \(A\) | Lower bound (%) | Local \(\alpha\) (a.u.) | Local \(\beta\) (%·day) | Local \(\eta\) (a.u./%·day) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0.0003 | 0 | 866.561 | 8009.985 | 0.108185 |
| 1 | 0.0003 | 20 | 778.405 | 8347.901 | 0.093246 |
| 1 | 0.0003 | 40 | 695.534 | 9132.193 | 0.076163 |
| 2 | 0.0003 | 0 | 2080.220 | 10316.167 | 0.201647 |
| 2 | 0.0003 | 20 | 2044.981 | 10396.167 | 0.196705 |
| 2 | 0.0003 | 40 | 2012.230 | 10621.940 | 0.189441 |
| 1 | 0.0001 | 0 | 917.293 | 10327.865 | 0.088817 |
| 1 | 0.001 | 0 | 634.880 | 4636.007 | 0.136945 |

### Comparison with published values

For the no-OCT schedule, local simulation results differ from the values printed in Table 1 and Table S1:

| Athlete | Source table | Published \(\alpha\) | Local \(\alpha\) | Published \(\beta\) | Local \(\beta\) |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | Table 1 | 598 | 686.642 | 12390 | 12485 |
| 2 | Table S1 | 2012 | 2055.261 | 12390 | 12485 |

For FBSM, the following differences are local results minus the rounded values printed in the relevant source tables. Positive values indicate a larger local result.

| Scenario | Source table | \(\Delta\alpha\) (a.u.) | \(\Delta\beta\) (%·day) |
| --- | --- | ---: | ---: |
| Athlete 1, \(A=0.0003\), lower bound 0 | Table 1 | +0.561 | -8.015 |
| Athlete 1, \(A=0.0003\), lower bound 20 | Table 1 | +0.405 | -14.099 |
| Athlete 1, \(A=0.0003\), lower bound 40 | Table 1 | +0.534 | -35.807 |
| Athlete 2, \(A=0.0003\), lower bound 0 | Table S1 | +0.220 | +16.167 |
| Athlete 2, \(A=0.0003\), lower bound 20 | Table S1 | -0.019 | -3.833 |
| Athlete 2, \(A=0.0003\), lower bound 40 | Table S1 | -0.770 | -32.060 |
| Athlete 1, \(A=0.0001\), lower bound 0 | Table 2 | +0.293 | -46.135 |
| Athlete 1, \(A=0.001\), lower bound 0 | Table 2 | -0.120 | -3.993 |

Thus, among the eight FBSM cases, terminal performance differs from the rounded published values by at most 0.771 a.u.; cumulative-load differences remain visible. For example, the Athlete 1 lower-bound-40 case differs by -35.807 %·day. These discrepancies are retained rather than hidden by changing tolerances.

### Grid refinement

Final integration corrected the diagnostic continuous-reference horizon on 4 December 2026. Supplementary Eq. (S25) is evaluated with the explicit competition time $T=128$ days, independently of the midpoint sample array. The previous helper incorrectly used its last midpoint (127.5 days on the daily grid). This correction changes only the continuous-reference columns and their error metrics; the FBSM solver, discrete analytical optimum and optimized schedules are unchanged. The helper also supports other explicit horizons. Nine regression cases check S25, alternate horizons and refinement. The earlier error figures are superseded by the values below.

Grid refinement was run at 1, 0.5, 0.25, and 0.125 day steps for both athletes and all three primary lower bounds. For the zero-lower-bound case, the discrete objective changes from 657.798 to 657.922 a.u. for Athlete 1 and from 1797.678 to 1798.600 a.u. for Athlete 2 between the 1-day and 0.125-day grids. The control RMSE against continuous Eq. (S25), sampled at interval midpoints, falls from 0.029280 to 0.000632 percentage points for Athlete 1 and from 0.193881 to 0.002198 for Athlete 2. This supports decreasing discrepancy between the piecewise-constant controls and the continuous control as the grid is refined; it is not evidence of physiological validity or exact workbook reproduction.

## Interpretation and limitations

The workbook's traditional schedule ends at 25 and differs in its intermediate taper values from the paper's stated schedule ending at 30. Member 1's source audit also found that workbook state trajectories align with daily impulse updates rather than the shared simulator's exact continuous propagation. The local no-OCT results therefore compare the paper's stated program under the shared continuous model; they are not an exact reproduction of the workbook's simulation.

For source-load comparisons, workbook rows for days 1-128 are mapped to model intervals 0-127; the workbook's day-zero load is a placeholder and is excluded. State comparisons use the same reported time nodes. Published tables, workbook outputs, and local model results are kept distinct in the [published-table comparison](../results/tables/member_2/published_table_comparison.csv) and [source comparison](../results/tables/member_2/source_comparison.csv).

This is a numerical OR scheduling study using simulated outputs. It includes no measured athlete data, patients, clinical outcomes, or physiological fatigue measurements. The model does not establish health benefit, injury prevention, or clinical effectiveness. Instructor approval of the reference, the topic's healthcare fit, and the proposed individual/team arrangement remain unconfirmed. Final integration verified the discrete FBSM and complete research workflow with Python 3.12.10 on 4 December 2026; this technical verification does not establish academic approval.

## Figures and reproducibility

The first figure compares the paper's prescribed no-OCT schedule simulated with the shared model against the publisher's workbook series. The second illustrates a representative daily FBSM case; remaining scenario plots are retained with the generated results.

![No-OCT schedule: local simulation and workbook comparison](../results/figures/member_2/athlete_1_traditional_schedule.png)

![Athlete 1 FBSM, zero lower bound: local simulation and workbook comparison](../results/figures/member_2/athlete_1_oct_lb0_fbsm.png)

The complete [baseline summary](../results/tables/member_2/baseline_summary.csv), [published-table comparison](../results/tables/member_2/published_table_comparison.csv), [analytical-control comparison](../results/tables/member_2/analytical_control_comparison.csv), [grid-refinement results](../results/tables/member_2/grid_refinement.csv), [convergence diagnostics](../results/tables/member_2/fbsm_convergence.csv), and [run manifest](../results/tables/member_2/run_manifest.json) record the scenarios, numerical settings, outputs, package versions, and source fingerprints. The original source files were unchanged during analysis.

From the repository root, run the analysis and test suite using the local Python 3.12 environment:

```powershell
.venv\Scripts\python -m scripts.member_2_analysis
.venv\Scripts\python -m pytest
```

The full suite reports 76 passed and one strict expected failure. That expected failure is Member 1's documented continuous/source reproduction diagnostic; it is not a failed Member 2 solver test. Fourteen focused tests cover the schedule, original scenarios, discrete-gradient finite differences, analytical discrete controls, nonconvergence, invalid inputs, terminal-node handling, and objective consistency.

The individual technical contribution comprises the no-OCT schedule, discrete-consistent FBSM, scenario and source-comparison workflow, numerical validation, generated baseline artifacts, focused tests, and this report section. These results remain subject to integration review and do not include Member 3's proposed improvement or a final comparative optimization.

## References

1. Yang, Y., and Lin, C. (2025). “Feasibility of Using Optimal Control Theory and Training-Performance Model to Design Optimal Training Programs for Athletes.” *Computer Modeling in Engineering & Sciences*, 143(3), 2767-2783. https://doi.org/10.32604/cmes.2025.064459.
2. Yang and Lin (2025), official *Supplementary material.docx*, Sections 2-4, Eqs. (S22)-(S25), Tables S1-S2; and official *Supplementary data.xlsx*, Sheets 1-21. These files are supplements to reference 1, not independent empirical studies. Provenance and source fingerprints are recorded in [SOURCES.md](../references/SOURCES.md).
