
# Optimal Training Load and Fatigue Management: A Constrained Optimal Control Approach Using SLSQP

**Course:** Operations Research in Healthcare

**Authors:** [Ali Mahmoud Ahmed , Ahmed Attay Kamal, Ahmed Hassan Bahr]

**Student IDs:** [1230338, 1230011, 2210002]

**Institution:** [Cairo University, Faculty of Engineering]

**Academic year:** 2026/2027

## Abstract

Training load scheduling involves balancing the positive effects of exercise on fitness against the negative effects of accumulated fatigue. This study investigates a mathematical optimization framework for designing training schedules using a fitness-fatigue model. Building on the optimal-control formulation of Yang and Lin (2025), a shared Python simulator was developed and used to reproduce traditional training and the original Forward-Backward Sweep Method (FBSM).

The original formulation was extended using Sequential Least Squares Quadratic Programming (SLSQP), incorporating accumulated-fatigue ceilings, prescribed recovery-day load restrictions and maximum consecutive daily training load changes. Both numerical optimization methods were verified against an independently derived discrete analytical solution.

All 24 original-problem validation trials and 40 comparative experiments satisfied their numerical acceptance criteria. Relative to original FBSM, the moderate combined constraint configuration reduced maximum modeled fatigue by 27.27% and 23.56% for two simulated athlete parameter sets, accompanied by terminal-performance reductions of 30.43% and 31.05%, respectively. Daily load-change constraints alone retained more than 97% of original terminal performance across all investigated limits but produced negligible peak-fatigue reductions.

The results demonstrate the flexibility of constrained optimization for representing fatigue-aware scheduling requirements and quantifying performance trade-offs. Potential applications include supervised exercise and rehabilitation planning. However, the simplified model, simulated data and exploratory constraint thresholds do not establish clinical effectiveness or physiological safety.

**Keywords:** Operations Research, Optimal Control Theory, Fitness-Fatigue Model, FBSM, SLSQP, Constrained Optimization, Training Load Scheduling.

## 1. Introduction

Exercise and athletic training produce both beneficial and adverse short-term effects. Repeated training can improve fitness, while excessive or insufficiently recovered workload can increase accumulated fatigue. Planning training over time therefore requires balancing competing effects rather than simply maximizing exercise intensity.

From an Operations Research perspective, training planning is a dynamic resource-allocation and scheduling problem. Training load represents a controllable decision variable, while fitness and fatigue represent states that evolve over time.

Yang and Lin (2025) investigated the application of Optimal Control Theory (OCT) to athletic training schedules using a fitness-fatigue training-performance model. Their formulation maximizes terminal performance while penalizing training effort and uses the Forward-Backward Sweep Method (FBSM) as its numerical optimization algorithm.

Although the original formulation includes training load bounds and a terminal fatigue penalty, it does not explicitly impose an intermediate accumulated-fatigue ceiling, periodic recovery requirements or limits on consecutive daily load changes.

An optimized schedule can consequently achieve a high mathematical objective while failing to satisfy additional operational requirements that a decision maker may wish to impose.

This study investigates how these requirements can be incorporated into the original optimization framework without changing its underlying fitness-fatigue dynamics or objective.

### 1.1 Research question

How can explicit fatigue, recovery and daily training load-change constraints be incorporated into the original training optimization problem, and what performance trade-offs result from their enforcement?

### 1.2 Research objectives

The objectives are to:

1. Verify and implement the original mathematical model.
2. Establish traditional training and original FBSM baselines.
3. Implement an alternative numerical optimizer using SLSQP.
4. Introduce explicit fatigue-management and training-schedule constraints.
5. Compare original and constrained solutions under consistent numerical conditions.
6. Investigate sensitivity to constraint levels and objective penalties.
7. Discuss the results from Operations Research and potential healthcare perspectives.

## 2. Mathematical Model and Data

### 2.1 Fitness-fatigue model

The original model describes fitness and fatigue through first-order differential equations:

$$
\frac{df(t)}{dt}
=
-\frac{f(t)}{\tau_1}+k_1w(t)
$$

$$
\frac{du(t)}{dt}
=
-\frac{u(t)}{\tau_2}+k_2w(t)
$$

Modeled performance is defined as:

$$
p(t)=f(t)-u(t)
$$

where:

| Symbol | Description |
| --- | --- |
| $w(t)$ | Training load |
| $f(t)$ | Modeled fitness |
| $u(t)$ | Modeled accumulated fatigue |
| $p(t)$ | Modeled performance |
| $\tau_1$ | Fitness decay time constant |
| $\tau_2$ | Fatigue decay time constant |
| $k_1$ | Fitness response gain |
| $k_2$ | Fatigue response gain |
| $T$ | Training horizon |

Training load is expressed in percentage points, time in days, and fitness, fatigue and performance in arbitrary model units (a.u.).

The primary experiments use zero initial fitness, fatigue and performance offset.

### 2.2 Original optimization objective

Following Yang and Lin (2025), the original objective is:

$$
\max_w J(w)
=
f(T)-u(T)
-
A\int_0^T w(t)^2\,dt
$$

subject to:

$$
M_1\leq w(t)\leq M_2
$$

where $A>0$ controls the penalty associated with training effort, and $M_1$ and $M_2$ are the minimum and maximum training loads.

The objective rewards terminal fitness while penalizing terminal fatigue and squared training effort.

The squared-load integral is distinct from the unsquared cumulative training load used when reporting training efficiency.

### 2.3 Athlete parameter sets

Two illustrative parameter sets from the original study are retained.

**Table 1. Model parameters and primary experimental settings.**

| Parameter | Athlete 1 | Athlete 2 |
| --- | ---: | ---: |
| Fitness time constant (days) | 25 | 30 |
| Fatigue time constant (days) | 10 | 5 |
| Fitness gain | 1 | 1 |
| Fatigue gain | 2 | 2 |
| Training horizon (days) | 128 | 128 |
| Initial fitness | 0 | 0 |
| Initial fatigue | 0 | 0 |
| Primary objective penalty | 0.0003 | 0.0003 |
| Primary load bounds (%) | 0-100 | 0-100 |

These parameter sets represent different modeled training-response patterns. They are not independently calibrated measurements from real athletes.

### 2.4 Supplementary data preparation

The official supplementary workbook contains 21 worksheets, each containing 129 time-node records from day 0 through day 128.

A total of 2,709 simulated records were processed.

The preprocessing workflow preserves source values, worksheet identifiers, missing state variables and original data provenance. No clipping, smoothing, imputation or correction of inconsistent source values was performed.

The original files were retained unchanged, and source-integrity fingerprints were recorded.

The dataset contains simulated trajectories rather than independent physiological observations.

### 2.5 Exact numerical simulation

For either state $x$, the underlying differential equation has the form:

$$
\frac{dx}{dt}=-\frac{x}{\tau}+kw(t)
$$

For a constant control $w_i$ over an interval of duration $h_i$, the exact transition is:

$$
x_{i+1}
=
e^{-h_i/\tau}x_i
+
k\tau(1-e^{-h_i/\tau})w_i
$$

The primary computational grid contains 129 nodes and 128 effective daily training intervals.

Training load is held constant within each interval. The terminal stored load is bookkeeping only and does not contribute an additional training interval.

The exact simulator was independently checked against analytical decay, constant-load solutions and high-accuracy numerical integration.

Independent zero-load and constant-load experiments agreed with their analytical solutions within approximately 9.1e-13 a.u.

![Independent constant-load verification](../results/figures/member_1/athlete_1_verification_constant50.png)

**Figure 1.** Independent analytical verification of the shared fitness-fatigue simulator.

## 3. Original Baseline Methodology

### 3.1 Traditional prescribed training

The traditional training program follows the schedule described in the original paper.

Training load is maintained at 100% for the first 120 days, followed by an eight-day taper ending at 30%.

The effective taper loads are:

| Training day | Load (%) |
| --- | ---: |
| 121 | 91.25 |
| 122 | 82.50 |
| 123 | 73.75 |
| 124 | 65.00 |
| 125 | 56.25 |
| 126 | 47.50 |
| 127 | 38.75 |
| 128 | 30.00 |

The prescribed schedule is evaluated using the same exact simulator as both optimization algorithms.

Its cumulative training load is 12,485 percentage-point days.

The traditional schedule is a fixed program rather than an optimized decision vector.

### 3.2 Forward-Backward Sweep Method

The original bounded optimization problem is implemented using a discrete-consistent Forward-Backward Sweep Method.

Define the exact state-transition coefficients:

$$
a_{x,i}=e^{-h_i/\tau_x}
$$

$$
b_{x,i}=k_x\tau_x(1-a_{x,i})
$$

The forward sweep calculates fitness and fatigue from the current training schedule.

The terminal adjoint conditions are:

$$
\lambda_{f,N}=1,
\qquad
\lambda_{u,N}=-1
$$

The backward adjoint recursions are:

$$
\lambda_{f,i}
=
a_{f,i}\lambda_{f,i+1}
$$

$$
\lambda_{u,i}
=
a_{u,i}\lambda_{u,i+1}
$$

The projected control update is:

$$
w_i^{\mathrm{candidate}}
=
\operatorname{clip}
\left(
\frac{
b_{f,i}\lambda_{f,i+1}
+
b_{u,i}\lambda_{u,i+1}
}{
2Ah_i
},
M_1,M_2
\right)
$$

Relaxation is applied to the control updates to support convergence.

The implementation uses an initial control of 50%, relaxation factor 0.5, numerical tolerance 1e-6 and a maximum of 500 iterations.

All eight original daily FBSM scenarios converged in 31-32 iterations.

### 3.3 Independent analytical reference

Because the state dynamics are linear and the training penalty is quadratic, the original discrete box-constrained problem has an analytical optimum.

Define:

$$
g_i=
k_1\tau_1
(1-e^{-h_i/\tau_1})
e^{-(T-t_{i+1})/\tau_1}
-
k_2\tau_2
(1-e^{-h_i/\tau_2})
e^{-(T-t_{i+1})/\tau_2}
$$

The optimal interval control is:

$$
w_i^*
=
\operatorname{clip}
\left(
\frac{g_i}{2Ah_i},
M_1,M_2
\right)
$$

This independently computed solution provides a reference for validating both numerical optimization methods.

The continuous reference in supplementary Eq. (S25) instead evaluates
$w(t)=\operatorname{clip}((k_1e^{(t-T)/\tau_1}-k_2e^{(t-T)/\tau_2})/(2A),M_1,M_2)$
at interval midpoints, using the explicit terminal time $T=128$ days. Final integration corrected an earlier diagnostic that incorrectly used the last evaluation midpoint as $T$. With lower bound zero, the daily control RMSE relative to this continuous reference is 0.029280 percentage points for Athlete 1 and 0.193881 for Athlete 2; at 0.125-day resolution it is 0.000632 and 0.002198. The production FBSM, discrete reference, SLSQP and primary conclusions are unaffected. Mathematical verification, publisher-result reproduction and physiological validation remain separate claims.

### 3.4 Publisher-source reproduction limitations

The original supplementary data and locally reproduced results do not agree exactly.

The source workbook's traditional taper ends at 25%, whereas the paper describes a taper ending at 30%. Additional discrepancies occur in state transitions, cumulative-load bookkeeping and supplementary table values.

The source audit also identified evidence of different daily impulse and continuous propagation conventions.

Across the eight original FBSM scenarios, locally calculated terminal performance differs from the rounded published values by at most approximately 0.771 a.u.

These discrepancies are documented rather than concealed by modifying the original data or relaxing numerical tolerances.

All subsequent comparisons use the internally consistent shared simulator and locally reproduced baseline.

## 4. Proposed Constrained Optimization Methodology

### 4.1 Research improvement

The proposed methodology retains the original mathematical dynamics and objective but introduces three additional restrictions.

These restrictions represent intermediate fatigue management, scheduled recovery and gradual training load transitions.

SLSQP is employed because it supports continuous optimization with explicit constraints.

### 4.2 Maximum accumulated fatigue

The fatigue state must satisfy:

$$
u(t)\leq U_{\max},
\qquad 0\leq t\leq T
$$

A reference fatigue equilibrium under constant maximum training load is:

$$
U_{\mathrm{reference}}
=
k_2\tau_2M_2
$$

With $M_2=100$, the reference values are 2,000 a.u. for Athlete 1 and 1,000 a.u. for Athlete 2.

The investigated fatigue ceilings correspond to 90%, 80%, 70% and 60% of these reference values.

The thresholds are mathematical experimental assumptions, not clinically validated fatigue limits.

### 4.3 Prescribed recovery days

Let $\mathcal R$ represent the set of prescribed recovery days.

The corresponding effective training controls must satisfy:

$$
w_{d-1}\leq W_r,
\qquad d\in\mathcal R
$$

where day numbering begins at 1 and effective control indexing begins at 0.

The experiments investigate recovery every seventh day with maximum loads of 20%, 10% and 0%, together with recovery every fifth day at a maximum load of 20%.

Recovery days are fixed before optimization. Consequently, no binary scheduling variables are required.

### 4.4 Daily training load-change constraints

The maximum absolute change between consecutive effective daily controls is restricted by:

$$
|w_{i+1}-w_i|\leq D_{\max}
$$

This condition is represented by two linear inequalities:

$$
w_{i+1}-w_i\leq D_{\max}
$$

$$
w_i-w_{i+1}\leq D_{\max}
$$

The investigated limits are 30, 20 and 10 percentage points.

Both increases and decreases are restricted.

### 4.5 Complete proposed formulation

The improved problem is:

$$
\max_w
\quad
f(T)-u(T)
-
A\int_0^T w(t)^2\,dt
$$

subject to:

$$
\begin{aligned}
\frac{df}{dt}&=-f/\tau_1+k_1w,\\
\frac{du}{dt}&=-u/\tau_2+k_2w,\\
f(0)&=u(0)=0,\\
M_1&\leq w_i\leq M_2,\\
u(t)&\leq U_{\max},\\
w_{d-1}&\leq W_r,\quad d\in\mathcal R,\\
|w_{i+1}-w_i|&\leq D_{\max}.
\end{aligned}
$$

The additional requirements restrict the original feasible region while leaving the optimization objective unchanged.

### 4.6 Discrete mathematical program

Exact state propagation permits fitness and fatigue to be expressed as affine functions of the training decision vector:

$$
\mathbf f=\mathbf c_f+F\mathbf w
$$

$$
\mathbf u=\mathbf c_u+U\mathbf w
$$

The resulting discrete objective is:

$$
J(\mathbf w)
=
c+\mathbf g^\top\mathbf w
-
A\sum_i h_iw_i^2
$$

The analytical gradient is:

$$
\nabla J
=
\mathbf g
-
2A\operatorname{diag}(\mathbf h)\mathbf w
$$

The Hessian is:

$$
\nabla^2J
=
-2A\operatorname{diag}(\mathbf h)
$$

Since $A>0$ and all interval durations are positive, the objective is strictly concave.

The additional constraints are linear inequalities or interval-specific bounds. Therefore, the feasible region is convex and bounded.

Whenever the feasible region is nonempty, the discrete optimization problem has a unique global maximizer.

### 4.7 SLSQP numerical implementation

The constrained problem is solved using SciPy's Sequential Least Squares Quadratic Programming implementation.

The solver minimizes the negative original objective using analytical gradients.

Decision variables and constraint rows are scaled internally to improve numerical conditioning.

The minimum-load schedule is checked for feasibility before optimization. Under the implemented constraint structure, this schedule minimizes fatigue at each node and satisfies compatible recovery and daily-change restrictions.

An infeasible problem is reported explicitly. A requested initial schedule that violates additional constraints is replaced with a feasible minimum-load starting schedule.

**Table 2. Numerical solver configuration.**

| Setting | FBSM | SLSQP |
| --- | ---: | ---: |
| Requested initial load (%) | 50 | 50 |
| Maximum iterations | 500 | 1000 |
| Relaxation factor | 0.5 | Not applicable |
| Numerical stopping setting | 1e-6 | ftol=1e-11 |
| Load feasibility tolerance (pp) | 1e-6 | 1e-6 |
| Fatigue feasibility tolerance (a.u.) | Not active | 1e-6 |

The numerical stopping settings of FBSM and SLSQP have different meanings and are not directly interchangeable.

The optimized training schedule is independently simulated and evaluated.

An optimization result is accepted only when convergence, objective consistency and native constraint feasibility are verified.

## 5. Experimental Design and Evaluation

### 5.1 Experimental scenarios

Forty comparative experiments were performed using both athlete parameter sets.

**Table 3. Comparative experiment catalog.**

| Experiment family | Scenarios |
| --- | ---: |
| Traditional and original solver controls | 6 |
| Fatigue sensitivity | 8 |
| Recovery sensitivity | 8 |
| Daily load-change sensitivity | 6 |
| Combined constraints | 4 |
| Objective penalty sensitivity | 8 |
| Total | 40 |

The primary combined configurations are specified in Table 4.

**Table 4. Combined constraint settings.**

| Parameter | Moderate | Strict |
| --- | ---: | ---: |
| Fatigue ceiling (% of reference equilibrium) | 80 | 60 |
| Recovery frequency (days) | 7 | 7 |
| Recovery maximum load (%) | 20 | 10 |
| Maximum daily load change (pp) | 30 | 20 |
| Objective penalty | 0.0003 | 0.0003 |

These configurations were defined before executing the comparative experiment catalog.

Each constrained optimization is compared against an original solution using identical model parameters, initial states, objective penalty, load bounds and numerical conventions.

### 5.2 Performance indicators

The evaluated indicators include terminal performance, maximum fatigue, cumulative training load, training efficiency, objective value, maximum daily change, computational time and constraint violations.

Cumulative training load is defined as:

$$
\beta=\sum_i h_iw_i
$$

Training efficiency is defined as:

$$
\eta=\frac{p(T)}{\beta}
$$

when $\beta>0$.

For zero cumulative training load, efficiency is undefined.

Training efficiency is a modeled performance-to-load ratio rather than an independently measured physiological indicator.

Percentage differences are calculated against the matched reference solution.

Constraint violations are evaluated separately in their original units.

## 6. Numerical Validation

### 6.1 Solver equivalence

Both FBSM and SLSQP were tested on the same original optimization problem without additional constraints.

Eight original scenarios were investigated, including both athlete parameter sets, alternative minimum training bounds and alternative penalty coefficients.

Three repetitions were executed for each scenario, producing 24 paired validation trials.

All 24 trials passed.

**Table 5. Maximum absolute errors against the independent discrete analytical optimum.**

| Metric | FBSM | SLSQP |
| --- | ---: | ---: |
| Training load (pp) | 4.66e-8 | 6.22e-13 |
| Objective value | 3.94e-7 | 3.18e-12 |
| Final performance (a.u.) | 5.13e-7 | 4.09e-12 |

These results demonstrate numerical agreement for the tested original formulation.

They do not establish universal numerical superiority of either solver for other optimization problems.

### 6.2 Computational performance

FBSM and SLSQP were timed using the same computational environment, with three repetitions per original scenario.

Median wall-clock times ranged from 0.02653 to 0.04479 seconds for FBSM and from 0.02846 to 0.17150 seconds for SLSQP.

FBSM was faster in seven of eight original scenarios.

![Original-problem computational time comparison](../results/figures/member_3/solver_runtime_comparison.png)

**Figure 2.** Median runtime comparison across eight original optimization scenarios.

FBSM benefits from the specialized structure of the original bounded problem.

SLSQP provides a flexible mechanism for incorporating the additional linear constraints without constructing a new problem-specific forward-backward update procedure.

### 6.3 Regression and feasibility verification

The final integration suite (4 December 2026, Python 3.12.10) reports 255 passed tests and one strict expected failure, including nine added continuous-reference regression cases.

The expected failure preserves a previously documented publisher-source reproduction discrepancy.

It is not associated with an unsuccessful SLSQP or FBSM optimization.

All 40 comparative experiments were accepted, all 36 matched comparisons were available, and all 22 nested-objective consistency checks passed.

**Table 6. Independent constraint feasibility verification.**

| Constraint | Active scenarios | Maximum violation |
| --- | ---: | ---: |
| Original training bounds | 40 | 0 pp |
| Maximum fatigue | 16 | 5.91e-12 a.u. |
| Recovery-day limits | 16 | 0 pp |
| Daily load-change limits | 14 | 1.17e-12 pp |

No recorded active constraint violation exceeded its declared numerical feasibility tolerance.

Small positive residuals are retained rather than rounded away in the machine-readable evidence.

## 7. Comparative Results

### 7.1 Athlete 1

**Table 7. Primary comparative results for Athlete 1.**

| Metric | Traditional | Original FBSM | Moderate SLSQP | Strict SLSQP |
| --- | ---: | ---: | ---: | ---: |
| Final performance | 686.642 | 866.561 | 602.878 | 397.675 |
| Maximum fatigue | 1999.988 | 1998.048 | 1453.084 | 946.061 |
| Cumulative load | 12485.000 | 8009.985 | 5933.964 | 4207.022 |
| Training efficiency | 0.054997 | 0.108185 | 0.101598 | 0.094526 |
| Objective value | 316.856 | 657.798 | 481.780 | 338.023 |
| Maximum daily change | 8.750 | 55.538 | 30.000 | 20.000 |

The moderate constrained configuration reduces maximum fatigue by 27.27% and cumulative training load by 25.92% relative to original FBSM.

However, terminal performance decreases by 30.43% and the original objective decreases by 26.76%.

The stricter combined configuration produces greater fatigue reductions but imposes a considerably larger performance cost.

![Athlete 1 training and state trajectories](../results/figures/member_3/athlete_1_trajectories.png)

**Figure 3.** Training, fitness, fatigue and performance trajectories for Athlete 1.

### 7.2 Athlete 2

**Table 8. Primary comparative results for Athlete 2.**

| Metric | Traditional | Original FBSM | Moderate SLSQP | Strict SLSQP |
| --- | ---: | ---: | ---: | ---: |
| Final performance | 2055.261 | 2080.220 | 1434.366 | 934.968 |
| Maximum fatigue | 1000.000 | 1000.000 | 764.373 | 500.163 |
| Cumulative load | 12485.000 | 10316.167 | 7501.557 | 5165.894 |
| Training efficiency | 0.164618 | 0.201647 | 0.191209 | 0.180989 |
| Objective value | 1685.476 | 1797.678 | 1271.164 | 856.630 |
| Maximum daily change | 8.750 | 77.088 | 30.000 | 20.000 |

The moderate constrained configuration reduces maximum fatigue by 23.56% and cumulative training load by 27.28%.

Terminal performance decreases by 31.05%, and maximum daily load change decreases by 61.08%.

![Athlete 2 training and state trajectories](../results/figures/member_3/athlete_2_trajectories.png)

**Figure 4.** Training, fitness, fatigue and performance trajectories for Athlete 2.

The original box-constrained SLSQP curves are omitted from Figures 3 and 4 because they numerically overlap the original FBSM curves.

### 7.3 Combined constraint trade-offs

**Table 9. Percentage changes of moderate constrained solutions relative to original FBSM.**

| Metric | Athlete 1 | Athlete 2 |
| --- | ---: | ---: |
| Final performance | -30.43% | -31.05% |
| Maximum fatigue | -27.27% | -23.56% |
| Cumulative load | -25.92% | -27.28% |
| Training efficiency | -6.09% | -5.18% |
| Objective value | -26.76% | -29.29% |
| Maximum daily change | -45.98% | -61.08% |

The combined configurations satisfy additional fatigue and scheduling requirements that the original optimization problem does not enforce.

Nevertheless, the original objective and terminal performance decrease.

The proposed formulation therefore offers a different operational trade-off rather than unconditional superiority over the original solution.

### 7.4 Computational time of primary configurations

**Table 10. Recorded single-run execution times.**

| Configuration | Athlete 1 (s) | Athlete 2 (s) |
| --- | ---: | ---: |
| Traditional simulation | 0.00134 | 0.00121 |
| Original FBSM | 0.03077 | 0.02954 |
| Original SLSQP | 1.27527 | 0.08959 |
| Moderate constrained SLSQP | 0.20661 | 0.31339 |
| Strict constrained SLSQP | 0.27787 | 0.30221 |

These measurements include the complete scenario execution and evaluation workflow.

The table reports individual measurements rather than repeated timing estimates.

The repeated validation timings in Section 6.2 provide the more appropriate evidence for original-problem solver runtime comparisons.

## 8. Sensitivity Analysis

### 8.1 Fatigue ceiling sensitivity

Reducing the permitted fatigue ceiling decreases the terminal performance of the optimized solutions in both investigated athlete cases.

**Table 11. Terminal performance under different fatigue ceilings.**

| Fatigue ceiling | Athlete 1 | Athlete 2 |
| --- | ---: | ---: |
| Original | 866.561 | 2080.220 |
| 90% | 787.477 | 1880.164 |
| 80% | 706.107 | 1678.294 |
| 70% | 623.231 | 1474.312 |
| 60% | 538.862 | 1268.403 |

An 80% fatigue ceiling reduces final performance by approximately 18.52% for Athlete 1 and 19.32% for Athlete 2.

The corresponding maximum-fatigue reductions are approximately 19.92% and 20.00%.

All fatigue-only configurations reach their specified fatigue ceilings within numerical tolerance.

### 8.2 Recovery-day sensitivity

**Table 12. Terminal performance under different recovery configurations.**

| Recovery configuration | Athlete 1 | Athlete 2 |
| --- | ---: | ---: |
| Original | 866.561 | 2080.220 |
| Every 7 days, 20% | 768.766 | 1844.370 |
| Every 7 days, 10% | 755.559 | 1814.000 |
| Every 7 days, 0% | 742.267 | 1783.629 |
| Every 5 days, 20% | 729.371 | 1751.291 |

Prescribed recovery days reduce cumulative training load and terminal performance.

However, recovery-only configurations can introduce abrupt changes in training load.

A weekly 20% recovery limit produces maximum consecutive load changes of approximately 80 percentage points, while complete-rest days can produce changes of approximately 100 percentage points.

Recovery restrictions alone therefore do not ensure gradual training transitions.

### 8.3 Daily load-change sensitivity

**Table 13. Terminal performance under different load-change limits.**

| Maximum daily change | Athlete 1 | Athlete 2 |
| --- | ---: | ---: |
| Original | 866.561 | 2080.220 |
| 30 pp | 865.325 | 2074.567 |
| 20 pp | 862.704 | 2064.594 |
| 10 pp | 851.587 | 2023.483 |

The 30-percentage-point restriction retains approximately 99.86% and 99.73% of original terminal performance for Athletes 1 and 2.

Even the 10-percentage-point restriction retains approximately 98.27% and 97.27%, respectively.

However, peak fatigue remains almost unchanged.

These results demonstrate that training smoothness and accumulated-fatigue reduction are distinct operational objectives.

![Athlete 1 constraint sensitivity](../results/figures/member_3/athlete_1_constraint_sensitivity.png)

**Figure 5.** Performance and peak-fatigue sensitivity to individual constraints for Athlete 1.

### 8.4 Interactions between constraints

The moderate combined solutions attain maximum fatigue values of 1453.084 and 764.373 a.u., compared with their specified ceilings of 1600 and 800 a.u.

The strict combined solutions attain 946.061 and 500.163 a.u., compared with ceilings of 1200 and 600 a.u.

Consequently, the fatigue constraints have positive slack in both combined configurations.

The simultaneous recovery and daily load-change restrictions are associated with additional fatigue reductions beyond those required by the imposed ceilings.

Nevertheless, the experiment catalog is not a complete factorial design, so the marginal contributions and interactions of every constraint combination have not been independently quantified.

### 8.5 Objective penalty sensitivity

**Table 14. Terminal performance under alternative objective penalties.**

| Athlete | Penalty A | Original SLSQP | Moderate constrained SLSQP |
| --- | ---: | ---: | ---: |
| 1 | 0.0001 | 917.293 | 630.132 |
| 1 | 0.0003 | 866.561 | 602.878 |
| 1 | 0.001 | 634.880 | 485.894 |
| 2 | 0.0001 | 2131.434 | 1459.318 |
| 2 | 0.0003 | 2080.220 | 1434.366 |
| 2 | 0.001 | 1868.266 | 1318.056 |

Increasing the objective penalty reduces cumulative training load and terminal performance while increasing the modeled training-efficiency ratio in the investigated configurations.

A higher efficiency ratio therefore does not necessarily imply higher absolute performance or a more desirable overall schedule.

Each constrained configuration is compared with an original solution using the same penalty coefficient.

## 9. Discussion

### 9.1 Operations Research interpretation

The study demonstrates how dynamic state equations can be transformed into a finite-dimensional constrained optimization problem.

The original objective expresses the decision maker's preference for terminal performance relative to training effort.

Additional requirements are introduced as explicit constraints instead of silently modifying the objective.

For two nested feasible regions,

$$
\mathcal F_{\mathrm{restricted}}
\subseteq
\mathcal F_{\mathrm{original}}
$$

the corresponding optimal objective values satisfy:

$$
J_{\mathrm{restricted}}^*
\leq
J_{\mathrm{original}}^*
$$

All 22 nested-objective checks were consistent with this mathematical relationship.

The reduction in the original objective under the constrained formulation is therefore expected rather than evidence of numerical solver failure.

The principal research contribution is the ability to represent additional operational requirements and quantify their costs.

The observed results suggest that daily load-change restrictions may be attractive when gradual transitions are the dominant requirement, whereas explicit fatigue ceilings provide a direct mechanism for limiting accumulated fatigue.

The moderate and strict combined configurations demonstrate the consequences of imposing several restrictions simultaneously.

No configuration can be considered universally preferable without specifying the decision maker's priorities and acceptable trade-offs.

### 9.2 Potential healthcare relevance

Fatigue-aware scheduling has potential applications in sports medicine, supervised exercise programs and rehabilitation planning.

Such problems may require balancing desired physical improvement against workload restrictions and prescribed recovery periods.

The proposed methodology illustrates how these requirements could be represented within a mathematical scheduling framework.

Nevertheless, the present model was developed for simulated athletic training rather than calibrated clinical rehabilitation.

No measured patient data, physiological fatigue markers, injury events or clinical outcomes were collected.

The investigated fatigue ceilings and recovery limits must not be interpreted as medical recommendations or validated safety thresholds.

A clinically applicable formulation would require suitable patient-specific data, healthcare expertise, validated physiological constraints and prospective outcome evaluation.

### 9.3 Research limitations

Several limitations affect interpretation of the results.

First, both the source data and newly generated trajectories are simulated. The two athlete parameter sets do not represent a statistically representative population.

Second, the underlying model uses simplified linear dynamics and constant response parameters.

Third, the additional constraint levels are exploratory assumptions rather than empirically established physiological limits.

Fourth, publisher-source numerical and bookkeeping discrepancies prevent a claim of exact reproduction of all original stored trajectories.

Fifth, exact state propagation removes integration approximation within each held-control interval but does not establish discretization-independent constrained optima.

Sixth, the original optimization problem has an independently verified analytical solution, whereas the constrained solutions have numerical convergence and independent feasibility checks but no separate constrained optimality certificate.

Seventh, runtime comparisons are specific to the executed implementation, software environment and computer.

Finally, fixed recovery dates limit scheduling flexibility. Joint optimization of recovery dates would require a different formulation, potentially involving discrete decision variables.

## 10. Conclusion

This study investigated training load optimization using a shared fitness-fatigue simulator, the original Forward-Backward Sweep Method and a proposed constrained SLSQP formulation.

The original numerical optimization problem was independently verified against its exact discrete analytical optimum.

The proposed extension incorporated intermediate fatigue ceilings, prescribed recovery-day restrictions and maximum consecutive daily load changes.

All 24 original-problem validation trials and 40 comparative experiments passed their numerical acceptance criteria.

The results show that daily load-change restrictions retain most original terminal performance but produce little reduction in accumulated fatigue. Explicit fatigue ceilings and prescribed recovery periods produce different performance-load trade-offs.

The combined configurations reduce modeled fatigue and training exposure substantially while imposing meaningful terminal-performance and objective-value costs.

The proposed methodology therefore provides a flexible framework for constrained scheduling and quantitative decision analysis rather than a universally superior training program.

Future research should investigate empirically calibrated parameters, healthcare-specific constraints, uncertainty in individual training responses, constrained optimality certificates and alternative recovery-scheduling formulations.

## 11. Reproducibility and Implementation

The complete implementation is written in Python using NumPy, SciPy, pandas and Matplotlib.

The shared simulator, baseline implementation, constrained optimizer, evaluation functions and experimental scripts are included in the project repository.

The Member 3 experiments were executed using Python 3.13.3, NumPy 2.5.5 and SciPy 1.18.1.

The final integrated regression suite reports 255 passed tests and one documented expected failure.

The following commands reproduce the research workflows from the repository root after activating the virtual environment:

First verify all original inputs with `python -m scripts.prepare_sources --download-missing-archive` (the complete local source package already includes the archive). See `docs/REPRODUCIBILITY.md` for the research lock, Windows setup and separate document dependencies. The accompanying source-code archive contains the authoritative final integration evidence; exported web links pinned to the earlier integrated commit provide historical context.

```powershell
python -m scripts.member_1_analysis
python -m scripts.member_2_analysis
python -m scripts.member_3_validation
python -m scripts.member_3_scenarios
python -m scripts.member_3_analysis
python -m scripts.member_3_figures
python -m pytest
```

Complete numerical outputs, including all 5,160 comparative trajectory records, are retained at full precision.

The following supplementary artifacts support reproducibility:

- [Source data inventory](../docs/DATA_INVENTORY.md)
- [Original baseline results](../results/tables/member_2/baseline_summary.csv)
- [Cross-solver validation](../results/tables/member_3/solver_validation.csv)
- [Complete scenario catalog](../results/tables/member_3/scenario_catalog.json)
- [Comparative results](../results/tables/member_3/comparison_summary.csv)
- [Complete trajectories](../results/tables/member_3/comparison_trajectories.csv)
- [Constraint trade-offs](../results/tables/member_3/constraint_tradeoffs.csv)
- [Constraint violations](../results/tables/member_3/constraint_violations.csv)
- [Experiment run manifest](../results/tables/member_3/run_manifest.json)

Project repository:

https://github.com/bahr74/OR-Training-Optimization

## 12. Individual Contributions

**Ahmed Hassan Bahr:** Original research analysis, mathematical model verification, supplementary data preparation, shared simulator implementation, independent numerical verification and source-reproduction analysis.

**Ahmed Attay Kamal:** Traditional training baseline, discrete FBSM implementation, analytical validation, original optimization experiments and baseline result interpretation.

**Ali Mahmoud Ahmed:** Additional constraint formulation, discrete state-response matrices, analytical objective gradients, constrained SLSQP implementation, independent feasibility evaluation, comparative experiments, sensitivity analysis and research visualization.

Individual contribution records are available in the corresponding report files:

- [Ahmed Hassan Bahr](member_1.md)
- [Ahmed Attay Kamal](member_2.md)
- [Ali Mahmoud Ahmed](member_3.md)

## References

[1] Yang, Y., and Lin, C.-Y. (2025). Feasibility of Using Optimal Control Theory and Training-Performance Model to Design Optimal Training Programs for Athletes. Computer Modeling in Engineering & Sciences, 143(3), 2767-2783. https://doi.org/10.32604/cmes.2025.064459

[2] Yang, Y., and Lin, C.-Y. (2025). Official supplementary material and supplementary data accompanying Reference 1. Source provenance and preserved filenames are documented in the project repository.
