
# Member 3 contribution: constrained training optimization and comparative evaluation

Final integration note, 4 December 2026: original experimental results and
formulations are retained. The current suite has 255 passes and one strict
expected source-reproduction failure after nine added Member 2 diagnostic
tests. Figure typography was refreshed; production results are unchanged.
See `docs/FINAL_VALIDATION.md` for final integration evidence.

**Project:** Optimal Training Load and Fatigue Management Using Optimal Control Theory  
**Contribution date:** 2 December 2026  
**Status:** Completed exploratory numerical implementation and comparative experiments. Final team approval and academic eligibility remain subject to confirmation.

## 1. Research motivation and objectives

Yang and Lin (2025) formulate athletic training planning as an optimal-control problem using a fitness-fatigue training-performance model. Their methodology balances terminal performance against training effort and uses the Forward-Backward Sweep Method (FBSM) to calculate optimized training schedules.

Although the original formulation penalizes terminal fatigue and squared training load, it does not explicitly restrict intermediate accumulated fatigue, prescribe periodic recovery days, or limit training load changes between consecutive days.

Consequently, an original optimal solution can achieve high modeled competition-day performance while exceeding a proposed intermediate fatigue threshold or producing abrupt changes in daily training intensity.

This contribution investigates the following research question:

**How can explicit fatigue, recovery and training load-change constraints be incorporated into the original optimal-control problem, and what performance trade-offs result from their enforcement?**

The objectives are to:

1. Implement an alternative numerical optimization method using Sequential Least Squares Quadratic Programming (SLSQP).
2. Extend the original optimization problem with explicit fatigue-management and training-schedule constraints.
3. Verify the alternative solver against FBSM and the exact discrete analytical optimum.
4. Compare traditional training, original optimized training and the proposed constrained approach.
5. Investigate sensitivity to constraint thresholds and the objective penalty.
6. Quantify performance, fatigue, training load, efficiency, feasibility and computational cost.

The proposed improvement concerns the mathematical formulation and its ability to represent additional scheduling requirements. It is not based on the assumption that SLSQP necessarily improves computational speed or that constrained optimization must increase the original objective value.

## 2. Proposed mathematical formulation

### 2.1. Shared fitness-fatigue model

The original continuous fitness-fatigue model is retained:

\[
\frac{df(t)}{dt}
=
-\frac{f(t)}{\tau_1}+k_1w(t)
\]

\[
\frac{du(t)}{dt}
=
-\frac{u(t)}{\tau_2}+k_2w(t)
\]

\[
p(t)=f(t)-u(t)
\]

Here, \(w(t)\) denotes training load, \(f(t)\) denotes fitness, \(u(t)\) denotes fatigue, and \(p(t)\) denotes modeled performance.

The original initial conditions are zero, and both published athlete parameter sets are retained.

| Parameter | Athlete 1 | Athlete 2 |
| --- | ---: | ---: |
| Fitness time constant (days) | 25 | 30 |
| Fatigue time constant (days) | 10 | 5 |
| Fitness gain | 1 | 1 |
| Fatigue gain | 2 | 2 |
| Training horizon (days) | 128 | 128 |
| Primary objective penalty | 0.0003 | 0.0003 |
| Primary training load bounds (%) | 0-100 | 0-100 |

Training load is expressed in percentage points. Fitness, fatigue and performance are conceptual states expressed in arbitrary units (a.u.), not directly measured physiological quantities.

### 2.2. Objective function

The original objective is preserved:

\[
\max_w J(w)
=
f(T)-u(T)
-
A\int_0^T w(t)^2\,dt
\]

where \(T=128\) days and \(A>0\) determines the penalty associated with training effort.

Retaining the original objective allows the effect of additional constraints to be investigated without simultaneously changing the optimization criterion.

### 2.3. Maximum accumulated fatigue constraint

The first additional constraint imposes an upper limit on the modeled fatigue state throughout the training horizon:

\[
u(t)\leq U_{\max},
\qquad t\in[0,T]
\]

The purpose is to restrict intermediate fatigue, rather than considering fatigue only through its contribution to terminal performance.

Under constant training load, the fatigue equilibrium is obtained from:

\[
0=-\frac{u}{\tau_2}+k_2w
\]

Therefore:

\[
u_{\mathrm{steady}}=k_2\tau_2w
\]

An athlete-specific reference fatigue level is defined using the maximum load of 100 percentage points:

\[
U_{\mathrm{reference}}
=
k_2\tau_2(100)
\]

This gives 2000 a.u. for Athlete 1 and 1000 a.u. for Athlete 2.

The experimental fatigue thresholds are defined as percentages of these reference equilibrium levels.

| Threshold | Athlete 1 (a.u.) | Athlete 2 (a.u.) |
| --- | ---: | ---: |
| 90% | 1800 | 900 |
| 80% | 1600 | 800 |
| 70% | 1400 | 700 |
| 60% | 1200 | 600 |

These values are transparent mathematical assumptions for sensitivity analysis. They are not clinically established fatigue limits.

### 2.4. Prescribed recovery-day constraints

The second improvement introduces a set of prescribed recovery days, denoted by \(\mathcal R\).

The training load on each recovery day must satisfy:

\[
w_i\leq W_r,
\qquad i\in\mathcal R
\]

where \(W_r\) denotes the maximum recovery-day training load.

Recovery days are numbered from 1 to 128. Day \(d\) corresponds to effective interval index \(d-1\).

The investigated configurations are:

| Recovery frequency | Maximum recovery load (%) |
| --- | ---: |
| Every seventh day | 20 |
| Every seventh day | 10 |
| Every seventh day | 0 |
| Every fifth day | 20 |

A seven-day recovery interval produces 18 prescribed recovery days, while a five-day interval produces 25.

Prescribing recovery dates before optimization avoids introducing binary decision variables. The resulting optimization problem remains continuous.

Recovery constraints must be consistent with the original minimum training load. For example, a recovery ceiling of 20% cannot coexist with a mandatory minimum load of 40% on the same interval.

The implementation explicitly rejects such contradictory specifications rather than silently changing either constraint.

### 2.5. Daily training load-change constraint

The third improvement restricts the magnitude of training load changes between consecutive daily intervals:

\[
|w_{i+1}-w_i|
\leq D_{\max}
\]

This is represented by two linear inequalities:

\[
w_{i+1}-w_i\leq D_{\max}
\]

\[
w_i-w_{i+1}\leq D_{\max}
\]

The restriction applies to both increases and decreases.

The experimental limits are 30, 20 and 10 percentage points per day.

Only transitions between effective training intervals are constrained. No preceding training load is assumed before the first interval, and the unused terminal bookkeeping load does not introduce an additional transition.

### 2.6. Complete constrained optimization problem

The proposed problem is:

\[
\begin{aligned}
\max_w \quad &
f(T)-u(T)-A\int_0^T w(t)^2\,dt\\
\text{subject to}\quad&
\frac{df}{dt}=-f/\tau_1+k_1w,\\
&
\frac{du}{dt}=-u/\tau_2+k_2w,\\
&
f(0)=u(0)=0,\\
&
M_1\leq w_i\leq M_2,\\
&
u(t)\leq U_{\max},\\
&
w_i\leq W_r,\quad i\in\mathcal R,\\
&
|w_{i+1}-w_i|\leq D_{\max}.
\end{aligned}
\]

The original model and objective are retained, while additional restrictions define a smaller feasible region.

## 3. Numerical methodology

### 3.1. Exact discrete state representation

The optimization uses the shared exact simulator on the daily grid from day 0 to day 128.

There are 129 time nodes and 128 effective left-held training controls.

For each state \(x\), representing either fitness or fatigue, the exact interval transition is:

\[
x_{i+1}=a_ix_i+b_iw_i
\]

where

\[
a_i=\exp(-h_i/\tau)
\]

and

\[
b_i=k\tau(1-a_i)
\]

with \(h_i=t_{i+1}-t_i\).

Because the state dynamics are linear, the complete trajectories can be represented as affine functions of the decision vector:

\[
\mathbf f=\mathbf c_f+F\mathbf w
\]

\[
\mathbf u=\mathbf c_u+U\mathbf w
\]

The matrices \(F\) and \(U\) describe the contribution of each training interval to subsequent fitness and fatigue states.

These state-response matrices are constructed independently and verified against the shared simulator.

### 3.2. Discrete objective and gradient

The discrete objective is:

\[
J(\mathbf w)
=
c+\mathbf g^\top\mathbf w
-
A\sum_i h_iw_i^2
\]

where

\[
c=c_f(T)-c_u(T)
\]

and

\[
\mathbf g=F_{T,:}-U_{T,:}.
\]

The analytical gradient is:

\[
\nabla J
=
\mathbf g
-
2A\operatorname{diag}(\mathbf h)\mathbf w
\]

The corresponding Hessian is:

\[
\nabla^2J
=
-2A\operatorname{diag}(\mathbf h)
\]

Since \(A>0\) and all interval durations are positive, the Hessian is negative definite. Therefore, the discrete objective is strictly concave.

The additional constraints are linear inequalities or interval-specific bounds. The feasible region is convex and bounded.

A nonempty feasible region consequently has a unique global maximizer of the discrete objective. This mathematical property supports the numerical approach, although solver convergence and feasibility checks alone do not constitute an independent certificate of exact constrained optimality.

### 3.3. Constraint representation

The fatigue ceiling is expressed as:

\[
U\mathbf w
\leq
U_{\max}\mathbf 1-\mathbf c_u
\]

The initial fatigue node is included in the constraint evaluation.

For left-held controls, each state changes monotonically toward its interval equilibrium. Therefore, the maximum fatigue within an interval occurs at one of its endpoints. Enforcing the fatigue ceiling at all time nodes also enforces it throughout the continuous held-control trajectory.

Recovery restrictions are implemented as modified upper bounds on the selected training intervals.

The daily load-change constraints are represented using a difference matrix \(D\):

\[
\begin{bmatrix}
D\\
-D
\end{bmatrix}
\mathbf w
\leq
D_{\max}\mathbf 1
\]

This representation avoids nondifferentiable absolute-value expressions inside the numerical solver.

### 3.4. SLSQP implementation

The proposed solver uses `scipy.optimize.minimize` with `method="SLSQP"`.

Since SciPy performs minimization, the implementation minimizes the negative original objective.

Decision variables are scaled internally:

\[
z_i=w_i/100
\]

The minimized objective is:

\[
\widetilde J(\mathbf z)
=
-J(100\mathbf z)/100
\]

Analytical gradients and positively scaled linear constraint rows are supplied to improve numerical conditioning.

| Numerical setting | Value |
| --- | ---: |
| Requested initial load (%) | 50 |
| Maximum iterations | 1000 |
| Scaled objective stopping tolerance | 1e-11 |
| Load feasibility tolerance (pp) | 1e-6 |
| Fatigue feasibility tolerance (a.u.) | 1e-6 |
| Objective comparison tolerance | 1e-5 |

The minimum-load schedule is checked before optimization. Under the implemented constraint structure, it minimizes modeled fatigue at every node and satisfies compatible recovery and daily-change restrictions.

If that schedule violates the fatigue ceiling beyond the declared feasibility tolerance, the problem is reported as infeasible.

The requested starting schedule is projected onto the interval bounds and checked independently. If it remains infeasible, the implementation uses the minimum-load schedule as a fallback.

Nonconverged runs retain their available final iterates and explicit failure status. They are excluded from successful comparative claims.

### 3.5. Independent solution evaluation

The optimized controls are reconstructed using Member 1's simulator.

The evaluation module independently calculates the objective, terminal states, cumulative training load, efficiency, maximum fatigue and constraint violations.

Solver convergence is accepted only when the returned result satisfies the independent feasibility and objective-consistency checks.

The maximum violations are recorded separately in their original units:

\[
v_f=
\max(0,\max_i u_i-U_{\max})
\]

\[
v_r=
\max_{i\in\mathcal R}
\max(0,w_i-W_r)
\]

\[
v_d=
\max_i
\max(0,|w_{i+1}-w_i|-D_{\max})
\]

Original training load-bound violations are also evaluated independently.

Inactive constraints are represented as unavailable or null values, rather than being confused with active constraints having zero violation.

## 4. Evaluation metrics

The following metrics are used consistently throughout the comparative experiments.

| Metric | Definition | Unit |
| --- | --- | --- |
| Final performance | \(p(T)\) | a.u. |
| Final fitness | \(f(T)\) | a.u. |
| Final fatigue | \(u(T)\) | a.u. |
| Maximum fatigue | \(\max_t u(t)\) | a.u. |
| Cumulative training load | \(\sum_i h_iw_i\) | %·day |
| Squared-load integral | \(\sum_i h_iw_i^2\) | squared pp·day |
| Training efficiency | \(p(T)/\sum_i h_iw_i\) | a.u./(%·day) |
| Objective value | Original penalized objective \(J\) | Model objective units |
| Maximum daily load change | \(\max_i|w_{i+1}-w_i|\) | pp |
| Computational time | Measured wall-clock time | seconds |
| Constraint violations | Maximum excess beyond each limit | Constraint-specific |

Training efficiency is undefined when cumulative training load is zero.

It is a model-based ratio and must not be interpreted as a clinically measured training efficiency indicator.

Comparisons hold the athlete parameters, initial conditions, horizon, numerical settings, objective and original bounds constant.

Percentage changes are calculated relative to the matched reference:

\[
\%\Delta m
=
100\frac{m_{\mathrm{candidate}}-m_{\mathrm{reference}}}
{m_{\mathrm{reference}}}
\]

Percentage changes are reported only for strictly positive reference values.

## 5. Numerical validation of SLSQP

Before evaluating the proposed constrained problem, SLSQP was tested on the original box-constrained formulation.

The validation covers all eight original optimized scenarios investigated by Member 2:

- Both athlete parameter sets with lower load bounds of 0%, 20% and 40%, using \(A=0.0003\).
- Athlete 1 with \(A=0.0001\) and \(A=0.001\), using a zero lower bound.

The exact discrete analytical solution is:

\[
w_i^*
=
\operatorname{clip}
\left(
\frac{g_i}{2Ah_i},M_1,M_2
\right)
\]

The analytical coefficients are independently computed from the exponential state responses.

Three repeated solver pairs were executed for each scenario, producing 24 validation trials.

All 24 trials passed the predefined numerical acceptance criteria.

### 5.1. Numerical accuracy

| Maximum absolute error | FBSM | SLSQP |
| --- | ---: | ---: |
| Training load (pp) | 4.66e-8 | 6.22e-13 |
| Objective value | 3.94e-7 | 3.18e-12 |
| Final performance (a.u.) | 5.13e-7 | 4.09e-12 |

Both numerical methods reproduce the same discrete analytical optimum within the selected tolerances.

The SLSQP errors are smaller in these experiments, but this does not establish a general superiority over FBSM for other optimal-control problems.

### 5.2. Computational time

Median wall-clock times from three repetitions are reported below.

| Scenario | FBSM (s) | SLSQP (s) |
| --- | ---: | ---: |
| Athlete 1, lower bound 0 | 0.04479 | 0.08643 |
| Athlete 1, lower bound 20 | 0.03732 | 0.10791 |
| Athlete 1, lower bound 40 | 0.02653 | 0.11891 |
| Athlete 2, lower bound 0 | 0.02915 | 0.09162 |
| Athlete 2, lower bound 20 | 0.03072 | 0.10160 |
| Athlete 2, lower bound 40 | 0.03389 | 0.10644 |
| Athlete 1, A=0.0001 | 0.03872 | 0.17150 |
| Athlete 1, A=0.001 | 0.03334 | 0.02846 |

FBSM is faster in seven of the eight original scenarios.

This is consistent with the specialized structure of the original bounded problem, for which the FBSM update is particularly simple.

SLSQP provides greater flexibility for incorporating the additional linear constraints without deriving a new problem-specific forward-backward sweep procedure.

The timing measurements include the implemented solver and evaluation workflow. They exclude reference construction, warm-up and file output. They are specific to the tested software environment and computer.

![Repeated original-problem solver runtime comparison](../results/figures/member_3/solver_runtime_comparison.png)

## 6. Experimental design

Forty comparative scenarios were investigated, with 20 scenarios for each athlete.

| Experimental family | Total scenarios |
| --- | ---: |
| Traditional and original solver controls | 6 |
| Fatigue ceiling sensitivity | 8 |
| Recovery-day sensitivity | 8 |
| Daily load-change sensitivity | 6 |
| Combined constraints | 4 |
| Objective penalty sensitivity | 8 |
| Total | 40 |

The primary combined configurations are:

| Parameter | Moderate | Strict |
| --- | ---: | ---: |
| Fatigue threshold (% of reference equilibrium) | 80 | 60 |
| Recovery frequency (days) | 7 | 7 |
| Recovery maximum load (%) | 20 | 10 |
| Maximum daily load change (pp) | 30 | 20 |
| Objective penalty | 0.0003 | 0.0003 |

The moderate configuration was specified as the primary combined experiment before execution. It was not selected retrospectively to maximize an observed result.

Every constrained experiment is compared against an original solution with the same athlete parameters, objective penalty and load bounds.

This distinction is especially important for penalty sensitivity, where objective values from different penalty coefficients are not treated as directly interchangeable.

## 7. Comparative results

All 40 experimental scenarios were accepted.

All 36 matched comparisons were available, and all 22 nested-objective consistency checks passed.

No unexpected objective comparison failures occurred.

The complete trajectories contain 5160 time-node records.

### 7.1. Athlete 1

| Metric | Traditional | Original FBSM | Combined moderate | Combined strict |
| --- | ---: | ---: | ---: | ---: |
| Final performance | 686.642 | 866.561 | 602.878 | 397.675 |
| Final fitness | 2202.930 | 1442.929 | 1014.737 | 671.261 |
| Final fatigue | 1516.288 | 576.369 | 411.859 | 273.586 |
| Maximum fatigue | 1999.988 | 1998.048 | 1453.084 | 946.061 |
| Cumulative load | 12485.000 | 8009.985 | 5933.964 | 4207.022 |
| Training efficiency | 0.054997 | 0.108185 | 0.101598 | 0.094526 |
| Objective value | 316.856 | 657.798 | 481.780 | 338.023 |
| Maximum daily change | 8.750 | 55.538 | 30.000 | 20.000 |

The moderate constrained schedule reduces peak fatigue by 27.27% and cumulative training load by 25.92% relative to original FBSM.

These reductions are accompanied by a 30.43% decrease in terminal performance and a 26.76% decrease in the original objective.

The strict configuration reduces peak fatigue by approximately 52.65%, but terminal performance falls by approximately 54.11% relative to the matched original solution.

The original SLSQP solution reproduces the FBSM results within numerical precision and is therefore not shown as a redundant trajectory.

![Athlete 1 training, fitness, fatigue and performance trajectories](../results/figures/member_3/athlete_1_trajectories.png)

### 7.2. Athlete 2

| Metric | Traditional | Original FBSM | Combined moderate | Combined strict |
| --- | ---: | ---: | ---: | ---: |
| Final performance | 2055.261 | 2080.220 | 1434.366 | 934.968 |
| Final fitness | 2670.678 | 2510.887 | 1783.367 | 1164.775 |
| Final fatigue | 615.416 | 430.667 | 349.001 | 229.807 |
| Maximum fatigue | 1000.000 | 1000.000 | 764.373 | 500.163 |
| Cumulative load | 12485.000 | 10316.167 | 7501.557 | 5165.894 |
| Training efficiency | 0.164618 | 0.201647 | 0.191209 | 0.180989 |
| Objective value | 1685.476 | 1797.678 | 1271.164 | 856.630 |
| Maximum daily change | 8.750 | 77.088 | 30.000 | 20.000 |

The moderate constrained configuration reduces peak fatigue by 23.56%, cumulative training load by 27.28% and maximum daily load change by 61.08% relative to original FBSM.

Terminal performance decreases by 31.05%, while the original objective decreases by 29.29%.

Under the strict configuration, peak fatigue is reduced by approximately 49.98% and terminal performance by 55.05%.

![Athlete 2 training, fitness, fatigue and performance trajectories](../results/figures/member_3/athlete_2_trajectories.png)

### 7.3. Moderate combined constraint trade-offs

| Metric | Athlete 1 change (%) | Athlete 2 change (%) |
| --- | ---: | ---: |
| Final performance | -30.43 | -31.05 |
| Maximum fatigue | -27.27 | -23.56 |
| Cumulative training load | -25.92 | -27.28 |
| Training efficiency | -6.09 | -5.18 |
| Objective value | -26.76 | -29.29 |
| Maximum daily load change | -45.98 | -61.08 |

The moderate constrained schedules have higher modeled training-efficiency ratios than the traditional schedules, but lower ratios than the original optimized schedules.

They also achieve lower terminal performance than the traditional schedules in both athlete cases.

Accordingly, the combined configuration cannot be described as universally superior. Its advantage is satisfying the specified scheduling restrictions and reducing modeled fatigue and training exposure.

## 8. Constraint feasibility

Each scenario was evaluated against its own active constraints.

| Constraint category | Active scenarios | Maximum recorded violation | Violations beyond tolerance |
| --- | ---: | ---: | ---: |
| Original load bounds | 40 | 0 pp | 0 |
| Fatigue ceiling | 16 | 5.91e-12 a.u. | 0 |
| Prescribed recovery days | 16 | 0 pp | 0 |
| Daily load changes | 14 | 1.17e-12 pp | 0 |

Small positive residuals are retained in the exported data. These are far below the declared numerical feasibility tolerances.

The original FBSM schedules were also independently evaluated against the moderate proposed constraints.

| Proposed restriction | Athlete 1 violation | Athlete 2 violation |
| --- | ---: | ---: |
| Fatigue ceiling (a.u.) | 398.048 | 200.000 |
| Recovery maximum load (pp) | 80.000 | 80.000 |
| Maximum daily change (pp) | 25.538 | 47.088 |

These results do not indicate that the original FBSM solver is incorrect. They show that its original mathematical formulation does not enforce the additional requirements.

The proposed constrained solutions satisfy those requirements within the selected numerical tolerances.

## 9. Sensitivity analysis

### 9.1. Maximum fatigue sensitivity

| Fatigue threshold | Athlete 1 performance | Athlete 2 performance |
| --- | ---: | ---: |
| Original | 866.561 | 2080.220 |
| 90% | 787.477 | 1880.164 |
| 80% | 706.107 | 1678.294 |
| 70% | 623.231 | 1474.312 |
| 60% | 538.862 | 1268.403 |

All tested fatigue-only solutions reach their corresponding fatigue ceilings within numerical tolerance.

An 80% fatigue threshold reduces terminal performance by approximately 18.52% for Athlete 1 and 19.32% for Athlete 2.

The results demonstrate a direct trade-off between restricting intermediate fatigue and maximizing modeled competition-day performance.

### 9.2. Recovery-day sensitivity

| Recovery configuration | Athlete 1 performance | Athlete 2 performance |
| --- | ---: | ---: |
| Original | 866.561 | 2080.220 |
| Every 7 days, 20% | 768.766 | 1844.370 |
| Every 7 days, 10% | 755.559 | 1814.000 |
| Every 7 days, 0% | 742.267 | 1783.629 |
| Every 5 days, 20% | 729.371 | 1751.291 |

Reducing the permitted recovery-day load decreases terminal performance under the tested seven-day recovery calendar.

A five-day recovery schedule with a 20% limit also produces lower terminal performance than the seven-day schedule with the same limit.

However, these two recovery calendars are not nested feasible regions. Their observed differences are experimental findings rather than a general mathematical monotonicity result.

For both athletes, recovery-only schedules with a 20% recovery limit produce maximum daily changes of approximately 80 percentage points.

Complete-rest schedules can produce changes of approximately 100 percentage points.

Thus, imposing periodic recovery days does not automatically ensure gradual training load transitions.

### 9.3. Daily load-change sensitivity

| Daily change limit | Athlete 1 performance | Athlete 2 performance |
| --- | ---: | ---: |
| Original | 866.561 | 2080.220 |
| 30 pp | 865.325 | 2074.567 |
| 20 pp | 862.704 | 2064.594 |
| 10 pp | 851.587 | 2023.483 |

A 30-percentage-point limit retains approximately 99.86% of original terminal performance for Athlete 1 and 99.73% for Athlete 2.

Even the 10-percentage-point limit retains approximately 98.27% and 97.27%, respectively.

In contrast, peak fatigue remains almost unchanged.

Daily load-change restrictions therefore offer a relatively low performance-cost mechanism for smoothing training schedules in these simulations, but they should not be interpreted as a substitute for explicit accumulated-fatigue control.

![Athlete 1 individual constraint sensitivity](../results/figures/member_3/athlete_1_constraint_sensitivity.png)

![Athlete 2 individual constraint sensitivity](../results/figures/member_3/athlete_2_constraint_sensitivity.png)

### 9.4. Combined constraints and interactions

The moderate combined configuration achieves maximum fatigue values of 1453.084 and 764.373 a.u., compared with the specified limits of 1600 and 800 a.u.

The strict combined configuration achieves maximum fatigue values of 946.061 and 500.163 a.u., compared with limits of 1200 and 600 a.u.

The fatigue ceilings therefore have positive slack in both combined configurations for both athletes.

This observation indicates that the combined recovery and daily load-change restrictions are associated with additional fatigue reductions beyond those required by the specified ceilings.

The isolated and combined experiments reveal important interactions between the constraints. However, the experimental catalog is not a complete factorial design, so it does not independently quantify every interaction or establish the marginal contribution of each restriction within every combined configuration.

![Athlete 1 observed performance-fatigue trade-offs](../results/figures/member_3/athlete_1_performance_fatigue_tradeoff.png)

![Athlete 2 observed performance-fatigue trade-offs](../results/figures/member_3/athlete_2_performance_fatigue_tradeoff.png)

These scatter plots represent observed outcomes from the investigated configurations. They are not claimed to constitute a complete Pareto frontier.

### 9.5. Objective penalty sensitivity

| Athlete | Penalty A | Original performance | Combined performance | Original efficiency | Combined efficiency |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0.0001 | 917.293 | 630.132 | 0.088817 | 0.085103 |
| 1 | 0.0003 | 866.561 | 602.878 | 0.108185 | 0.101598 |
| 1 | 0.001 | 634.880 | 485.894 | 0.136945 | 0.128925 |
| 2 | 0.0001 | 2131.434 | 1459.318 | 0.174250 | 0.170961 |
| 2 | 0.0003 | 2080.220 | 1434.366 | 0.201647 | 0.191209 |
| 2 | 0.001 | 1868.266 | 1318.056 | 0.262263 | 0.243241 |

Increasing the penalty coefficient reduces cumulative training load and terminal performance while increasing the reported training-efficiency ratio in the investigated configurations.

A higher efficiency ratio does not necessarily imply a more desirable solution, because it may accompany a substantial decrease in absolute terminal performance.

The objective penalty and additional constraints should therefore be selected according to the intended decision-making requirements rather than efficiency alone.

[Additional Athlete 1 penalty sensitivity figure](../results/figures/member_3/athlete_1_penalty_sensitivity.png).

[Additional Athlete 2 penalty sensitivity figure](../results/figures/member_3/athlete_2_penalty_sensitivity.png).

## 10. Operations research interpretation

The study demonstrates how a continuous dynamic scheduling problem can be transformed into a finite-dimensional constrained mathematical program.

The original fitness-fatigue equations determine the state transitions, while the objective expresses a trade-off between terminal performance and training effort.

The proposed constraints incorporate additional operational requirements directly into the feasible region.

This distinction between an objective and a constraint is central to operations research.

A decision maker may wish to maximize terminal performance, but only among schedules that respect predetermined restrictions.

When additional restrictions exclude the original optimum, the optimal value of the unchanged objective cannot increase.

All 22 nested-objective checks passed. The observed objective reductions are therefore consistent with the mathematical relationship between restricted and unrestricted feasible regions.

The proposed approach provides a reproducible framework for investigating these trade-offs, rather than assuming that one training schedule satisfies every possible decision-making preference.

## 11. Potential healthcare relevance

The proposed mathematical structure has potential relevance to fatigue-aware exercise scheduling and workload management.

Related scheduling questions may arise in sports medicine, supervised exercise programs and rehabilitation planning, where performance or functional improvement must be balanced against individual workload limitations and prescribed recovery periods.

The proposed constraints illustrate how such requirements could be represented mathematically:

- Fatigue ceilings represent limits on a modeled accumulated state.
- Recovery-day constraints represent prescribed periods of reduced workload.
- Daily load-change constraints represent restrictions on abrupt workload transitions.

However, the model used in this study was not calibrated to patients, rehabilitation populations or measured physiological fatigue.

The experimental results do not establish safe exercise intensities, injury prevention, rehabilitation effectiveness or clinical outcomes.

A healthcare application would require suitable clinical data, domain-expert input, validated patient-specific constraints, additional physiological variables and appropriate evaluation.

The contribution is therefore an exploratory operations research scheduling framework with potential healthcare relevance, rather than a clinically validated decision-support system.

## 12. Research limitations

Several limitations must be considered.

First, the original source data and all newly generated results are simulated. No measured athlete or patient outcomes were collected.

Second, the fatigue and fitness states are simplified linear representations with fixed time constants and gains. They do not capture the full complexity of physiological adaptation, injury risk, individual recovery variability or changing health conditions.

Third, the additional constraint thresholds are experimental assumptions. The selected fatigue percentages, recovery schedules and daily load-change limits are not medically validated.

Fourth, the proposed method is evaluated primarily on a daily discretization. Exact held-control state propagation eliminates state-integration approximation within those intervals, but it does not establish discretization-independent constrained optima.

Fifth, the constrained SLSQP results have independent feasibility and objective-consistency checks, but no separate constrained analytical optimum or independently computed KKT certificate is provided.

Sixth, the original publisher's numerical conventions and some supplementary workbook discrepancies remain unresolved. Comparisons therefore use the internally consistent shared simulator and locally reproduced baseline, not silently corrected publisher values.

Seventh, computational times depend on the machine, numerical library versions and implementation details. Three repetitions per original validation scenario provide a limited timing comparison, not a general algorithm benchmark.

Eighth, prescribed recovery days are fixed before optimization. Optimizing their dates jointly would require a different formulation, potentially including discrete decision variables.

Finally, instructor reference approval, healthcare-topic eligibility, the individual/team assessment arrangement and final team confirmation of the proposed restrictions remain to be documented.

## 13. Conclusion

This contribution extended the original optimal-control training model by introducing an accumulated-fatigue ceiling, prescribed recovery-day restrictions and maximum daily training load-change limits.

The SLSQP implementation reproduced the original discrete analytical optimum across all 24 validation trials and supported the additional constraints through a unified numerical formulation.

All 40 comparative experimental scenarios satisfied their acceptance criteria. All active constraints were satisfied within the declared numerical feasibility tolerances.

The experiments revealed that daily load-change limits alone retain most original terminal performance but provide little peak-fatigue reduction. Fatigue-only restrictions directly reduce peak fatigue, while prescribed recovery days reduce training exposure but can introduce abrupt load changes.

The combined configurations reduce modeled peak fatigue and training load substantially, but at meaningful terminal-performance and objective-value costs.

Consequently, the proposed method should not be interpreted as a universally better performance-maximization algorithm. Its principal contribution is the ability to optimize training schedules under explicit additional requirements and quantify the resulting trade-offs.

Future work should investigate empirically calibrated parameters, validated healthcare-specific constraints, uncertainty in individual responses, constrained optimality certificates and alternative recovery-scheduling formulations.

## 14. Implementation and reproducibility

The implementation is contained in:

| File | Responsibility |
| --- | --- |
| `src/improvement.py` | Discrete optimization mathematics and constrained SLSQP |
| `src/evaluation.py` | Exact integrals, metrics, violations and matched comparisons |
| `scripts/member_3_validation.py` | FBSM/SLSQP/analytical validation |
| `scripts/member_3_scenarios.py` | Experimental scenario catalog |
| `scripts/member_3_analysis.py` | Comparative experiment execution and export |
| `scripts/member_3_figures.py` | Research figures and primary results table |
| `tests/test_member_3_*.py` | Member 3 numerical and integration verification |

The recorded research evidence includes:

- [Solver validation results](../results/tables/member_3/solver_validation.csv)
- [Solver validation manifest](../results/tables/member_3/solver_validation_manifest.json)
- [Experimental scenario catalog](../results/tables/member_3/scenario_catalog.json)
- [Complete comparative summary](../results/tables/member_3/comparison_summary.csv)
- [Complete training and state trajectories](../results/tables/member_3/comparison_trajectories.csv)
- [Matched constraint trade-offs](../results/tables/member_3/constraint_tradeoffs.csv)
- [Independent constraint violations](../results/tables/member_3/constraint_violations.csv)
- [Nested objective checks](../results/tables/member_3/nested_objective_checks.csv)
- [Primary results](../results/tables/member_3/primary_results.csv)
- [Experiment run manifest](../results/tables/member_3/run_manifest.json)
- [Figure generation manifest](../results/figures/member_3/figure_manifest.json)

The numerical experiments were executed using Python 3.13.3, NumPy 2.5.5 and SciPy 1.18.1.

The figures were generated using Matplotlib 3.11.2 and pandas 3.1.1.

From the repository root, activate the existing local environment and execute:

```powershell
.\.venv\Scripts\Activate.ps1

python -m scripts.member_3_validation
python -m scripts.member_3_scenarios
python -m scripts.member_3_analysis
python -m scripts.member_3_figures
python -m pytest
```

The recorded full regression suite reports 255 passed tests and one expected failure.

The expected failure is the previously documented strict Member 1 publisher-source reproduction diagnostic. It is not a failed constrained optimization test.

Nine research figures were generated in PNG and SVG formats, together with a figure-generation manifest and a primary results table.

Full-precision numerical outputs are preserved in the CSV files. Values in this report are rounded for presentation only.

## 15. Individual technical contribution

Member 3's contribution comprises:

1. Implementation of exact training load integration and reusable evaluation metrics.
2. Formulation of three additional optimization constraints.
3. Derivation of exact discrete state-response matrices and analytical objective gradients.
4. Implementation of the constrained SLSQP solver.
5. Independent convergence, feasibility and objective-consistency verification.
6. Validation against the original FBSM and analytical solutions.
7. Design and execution of forty comparative experimental scenarios.
8. Quantitative analysis of performance-fatigue trade-offs and parameter sensitivity.
9. Generation of reproducible research tables and figures.
10. Preparation of the proposed methodology, comparative results and discussion.

The shared simulator and original baseline implementation developed by Members 1 and 2 are retained and reused without modification.

## References

1. Yang, Y., and Lin, C. (2025). “Feasibility of Using Optimal Control Theory and Training-Performance Model to Design Optimal Training Programs for Athletes.” *Computer Modeling in Engineering & Sciences*, 143(3), 2767-2783. https://doi.org/10.32604/cmes.2025.064459.

2. Yang and Lin (2025). Official supplementary material and supplementary data accompanying Reference 1. These contain simulated scenarios and analytical derivations, not independent empirical studies. See [source provenance](../references/SOURCES.md).

3. SciPy optimization implementation: `scipy.optimize.minimize`, using `method="SLSQP"` and linear constraints. The executed library version is recorded in the experiment manifests.
