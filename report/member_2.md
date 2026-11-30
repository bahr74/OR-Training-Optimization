# Member 2 contribution: original baseline and FBSM

**Status:** exploratory technical contribution, 30 November 2026. Instructor approval of the reference, sports-training eligibility, and the proposed individual/team arrangement remain unconfirmed. These simulation results are not evidence of athlete outcomes, clinical effectiveness, or physiological fatigue validation.

## Scope and method

Member 2 implemented the paper's no-OCT reference schedule separately from the original OCT optimizer. The no-OCT schedule uses the paper's stated 128-day program: 100 percent for the first 120 daily intervals, followed by eight daily taper loads from 91.25 to 30 percent. It uses Member 1's exact continuous simulator and left-held interval convention. This schedule is not substituted with workbook values: the workbook has a different taper and is based on different discrete state updates.

The bounded optimizer is a fixed-grid Forward-Backward Sweep Method (FBSM) using the continuous model and objective from Yang and Lin (2025), Eqs. (5)-(12), and the supplementary analytical control, Eqs. (S22)-(S25). On an interval of length \(h_i\), the exact state transition is

```text
x_(i+1) = d_(x,i) * x_i + b_(x,i) * w_i
d_(x,i) = exp(-h_i / tau_x)
b_(x,i) = k_x * tau_x * (1 - d_(x,i))
```

The backward sweep applies the discrete adjoint of that exact transition, with terminal adjoints `lambda_fitness(T)=1` and `lambda_fatigue(T)=-1`. The bounded update maximizes the same interval objective:

```text
w_i_candidate = clip(
    (b_fitness,i * lambda_fitness,i+1
     + b_fatigue,i * lambda_fatigue,i+1) / (2 * A * h_i),
    lower_bound, upper_bound
)
```

Thus this is an exact-propagation, discrete-adjoint FBSM, not a claim to have reproduced the publisher's undocumented internal discretization. The primary grid is daily, from day 0 to day 128, with 128 effective left-held controls; the terminal stored control repeats the last effective value. The relaxation is 0.5, the absolute tolerance is \(10^{-6}\), and the maximum is 500 iterations. Convergence checks the fixed-point control residual and successive state and adjoint changes. Objective values use the exact left-interval integral of squared load.

## Local results

The following are locally generated results, not values reported by the paper. All eight FBSM scenarios converged in 31-32 iterations, with zero measured bound violation. Their maximum control residual against an independently derived optimum of the same discrete objective was \(4.66\times10^{-8}\) percentage points. The separate continuous Eq. (S25) control comparison is a grid-resolution check, not an expectation that piecewise-constant daily controls equal the continuous control pointwise.

| Athlete | Lower bound (%) | A | Terminal performance (a.u.) | Cumulative load (%·day) | Efficiency (a.u./%·day) | Iterations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0.0003 | 866.561 | 8009.985 | 0.108185 | 32 |
| 1 | 20 | 0.0003 | 778.405 | 8347.901 | 0.093246 | 32 |
| 1 | 40 | 0.0003 | 695.534 | 9132.193 | 0.076163 | 32 |
| 2 | 0 | 0.0003 | 2080.220 | 10316.167 | 0.201647 | 32 |
| 2 | 20 | 0.0003 | 2044.981 | 10396.167 | 0.196705 | 32 |
| 2 | 40 | 0.0003 | 2012.230 | 10621.940 | 0.189441 | 32 |
| 1 | 0 | 0.0001 | 917.293 | 10327.865 | 0.088817 | 32 |
| 1 | 0 | 0.001 | 634.880 | 4636.007 | 0.136945 | 31 |

Efficiency is terminal performance divided by the unsquared cumulative load. It is reported separately from the squared-load objective penalty.

The grid-refinement objective generally increases and stabilizes at finer resolutions. For the zero-lower-bound case, the local objective changed from 657.798 to 657.922 a.u. for Athlete 1 and from 1797.678 to 1798.600 a.u. for Athlete 2 between 1-day and 0.125-day steps. The control RMSE against continuous Eq. (S25) sampled at interval midpoints decreased from 2.9999 to 0.4131 percentage points for Athlete 1 and from 6.8356 to 0.8028 for Athlete 2. All grid-refinement outputs are retained; they are numerical convergence checks, not clinical or source-validation claims.

## Source comparison and limitations

The workbook day-zero load is a placeholder for its daily schedule. For control comparison, source rows for days 1-128 are aligned to the model's intervals 0-127; state comparisons use the same reported time nodes. Published table values, workbook values, and local model results are separately retained in the comparison outputs.

The FBSM terminal performance differs from the rounded published values by at most 0.771 a.u. over these eight scenarios. Cumulative-load differences remain visible (for example, -35.807 %·day for Athlete 1 with lower bound 40). They are not hidden by tolerance changes. The no-OCT paper schedule gives local terminal performance 686.642 a.u. and cumulative load 12485 %·day for Athlete 1, versus the published Table 1 values 598 and 12390. For Athlete 2, the corresponding local terminal performance is 2055.261 a.u., versus 2012 in Table S1. The source workbook uses a taper ending at 25 rather than the paper's 30, and Member 1 found that its state trajectories align with discrete impulse updates rather than exact continuous propagation. These distinctions prevent an exact reproduction claim.

No optimization is performed for Member 3's proposed changes. No fatigue ceiling, recovery constraint, SLSQP solver, or final comparative optimization was added. The original workbook and reference files were not edited.

## Reproducibility

Run from the repository root using the local Python 3.12 environment:

```powershell
.venv\Scripts\python -m scripts.member_2_analysis
.venv\Scripts\python -m pytest
```

The focused Member 2 test file covers the paper schedule, six main bound scenarios, discrete-gradient finite differences, analytical discrete controls, nonconvergence reporting, invalid inputs, terminal-node handling, and objective consistency. The full suite completed with 76 passes and one existing strict expected failure for Member 1's documented continuous/source reproduction limitation. Environment versions, solver options, scenario settings, and source fingerprints are recorded in the Member 2 run manifest.
