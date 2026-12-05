

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

# Final Presentation and Oral Defense Guide

## Project

Optimal Training Load and Fatigue Management:
A Constrained Optimal Control Approach Using SLSQP

Course: Operations Research in Healthcare

Institution: Cairo University, Faculty of Engineering

Academic year: 2026/2027

## Presentation objectives

- Explain the original research problem and mathematical model.
- Demonstrate understanding of the original FBSM algorithm.
- Explain the proposed constrained optimization methodology.
- Present verified numerical results.
- Discuss the performance-fatigue trade-offs.
- Distinguish numerical verification from clinical validation.
- Clearly identify each member's individual contribution.

The historical outline below is superseded by `report/presentation_guide.md`: 11 main slides, ten minutes, two optional backups. Use that guide for delivery; retain the questions below as technical preparation.

---

## Part 1 — Introduction and mathematical foundation

Presenter: Ahmed Hassan Bahr

### Slide 1 — Project introduction

Good morning.

Our project investigates optimal training load and fatigue
management using Operations Research and Optimal Control Theory.

We selected a research paper published in 2025 by Yi Yang and
Che-Yu Lin.

Our work reproduces the original mathematical formulation and
extends it by introducing explicit fatigue and scheduling
constraints.

We implemented the complete numerical methodology in Python
and evaluated its performance using two simulated athlete
parameter sets.

### Slide 2 — Research problem

The main challenge in training planning is balancing fitness
improvement against accumulated fatigue.

Increasing training load does not necessarily improve performance
on the target competition day because training also produces
fatigue.

From an Operations Research perspective, this is a dynamic
optimization problem.

Training load is our decision variable, while fitness and
fatigue are dynamic state variables.

Our research question is how training schedules can be optimized
while satisfying additional fatigue, recovery and daily
load-change restrictions.

### Slide 3 — Original paper and research gap

The original paper uses a fitness-fatigue model combined with
Optimal Control Theory.

The numerical algorithm used in the original study is the
Forward-Backward Sweep Method, commonly called FBSM.

The original formulation includes training load bounds and
penalizes training effort.

However, it does not explicitly impose the intermediate fatigue
ceilings, prescribed recovery days and consecutive daily
load-change limits investigated in our project.

These additional restrictions form the research extension.

### Slide 4 — Mathematical model

The model consists of two first-order differential equations.

The first equation describes how fitness increases with training
load and decays over time.

The second equation describes accumulated fatigue using a
similar structure but different time constants and gains.

Performance is calculated as fitness minus fatigue when the
performance offset is zero.

The objective maximizes terminal fitness minus terminal fatigue
and a penalty proportional to the integral of squared training
load.

We investigate two parameter sets over a 128-day horizon.

The difference between fitness and fatigue decay rates is
important because reducing training before the final day can
allow fatigue to decrease faster than fitness.

### Slide 5 — Data and model verification

The original supplementary workbook contains 21 worksheets and
2,709 simulated time-node records.

We retained the original data and documented the preprocessing
workflow.

The simulator uses exact state propagation for piecewise
constant training loads.

Independent analytical experiments were used to verify the
implementation.

The numerical state errors in those experiments were approximately
9.1e-13 arbitrary units or smaller.

We also identified discrepancies between the publisher's
stored trajectories and the stated continuous model.

We documented these discrepancies rather than modifying the
original data to force agreement.

The resulting simulator provides the common numerical foundation
for both optimization algorithms.

Transition:

The next part explains how the traditional training baseline
and original FBSM were implemented.

---

## Part 2 — Original baseline and FBSM

Presenter: Ahmed Attay Kamal

### Slide 6 — Baseline methodology

We first implemented the traditional training schedule
described in the original paper.

The training load remains at 100 percent for the first 120 days,
followed by an eight-day taper ending at 30 percent.

We then implemented a discrete-consistent version of the
Forward-Backward Sweep Method.

The algorithm begins with an initial training schedule.

It performs forward simulation of the state equations, followed
by backward calculation of the adjoint variables.

These adjoint variables are used to calculate an updated
training control.

The update is projected onto the permissible training load
bounds and relaxed before the next iteration.

This procedure continues until the convergence criteria are
satisfied.

### Slide 7 — Original optimization results

For Athlete 1, the original FBSM increases terminal modeled
performance from approximately 686.64 to 866.56 while reducing
cumulative training load from 12,485 to approximately 8,009.99.

For Athlete 2, terminal performance increases from approximately
2,055.26 to 2,080.22 while cumulative load decreases to
approximately 10,316.17.

All eight original daily FBSM scenarios converged in 31 to
32 iterations.

The original optimized schedules were also checked against
an independently derived discrete analytical solution.

The results establish the baseline against which the proposed
constrained formulation is evaluated.

Transition:

The following section introduces the additional optimization
constraints and explains how they affect the original solution.

---

## Part 3 — Proposed constrained optimization

Presenter: Ali Mahmoud Ahmed

### Slide 8 — Additional constraints

My contribution extends the original optimization formulation
by introducing three additional restrictions.

The first is a maximum accumulated-fatigue constraint.

Unlike the original formulation, which penalizes fatigue at the
terminal time, this constraint limits the fatigue state
throughout the training horizon.

The second restriction introduces prescribed recovery days.

For example, in the moderate configuration, every seventh
training day has a maximum permitted load of 20 percent.

The third restriction limits the absolute change between
consecutive daily training loads.

This prevents changes greater than a selected number of
percentage points in either direction.

The purpose is to represent additional operational requirements
without changing the original mathematical dynamics or objective.

These constraint thresholds are exploratory mathematical
assumptions rather than clinically validated limits.

### Slide 9 — Why SLSQP?

To implement the extended formulation, I used Sequential Least
Squares Quadratic Programming.

The exact state equations allow fitness and fatigue to be
expressed as affine functions of the complete training-load
decision vector.

Consequently, the objective becomes a linear terminal-state
contribution minus a quadratic training-load penalty.

Its analytical gradient can be computed directly.

The additional fatigue and daily load-change restrictions can
be represented as linear inequalities.

Recovery-day restrictions can be represented as individual
upper bounds.

The objective is strictly concave because the penalty coefficient
and interval durations are positive.

The feasible region is convex.

Therefore, whenever the feasible region is nonempty, the
discrete mathematical problem has a unique global maximizer.

SLSQP provides a numerical mechanism for solving this constrained
problem.

I also independently simulate every returned schedule and verify
its objective value and constraint feasibility.

### Slide 10 — Numerical validation

Before evaluating the additional constraints, I verified SLSQP
against the original optimization problem.

Both FBSM and SLSQP were compared with an independently derived
discrete analytical solution.

We tested eight original configurations with three repetitions
each, producing 24 paired validation trials.

All validation trials passed.

The maximum training-control error was approximately 4.66e-8
percentage points for FBSM and 6.22e-13 for SLSQP.

This demonstrates numerical agreement between the methods for
the original formulation.

It does not establish that SLSQP is universally superior.

In fact, FBSM was faster in seven of the eight original-problem
runtime comparisons.

The main advantage of SLSQP in this project is its flexible
handling of additional constraints.

### Slide 11 — Comparative results

After validating the original problem, I evaluated 40 comparative
scenarios across both athlete parameter sets.

The moderate combined configuration uses a fatigue ceiling
equal to 80 percent of the theoretical reference equilibrium,
weekly recovery days limited to 20 percent load, and a maximum
daily load change of 30 percentage points.

For Athlete 1, maximum fatigue decreases by 27.27 percent and
cumulative load decreases by 25.92 percent.

However, terminal performance decreases by 30.43 percent.

For Athlete 2, maximum fatigue decreases by 23.56 percent and
cumulative load decreases by 27.28 percent.

Terminal performance decreases by 31.05 percent.

These results are important because they quantify the costs of
enforcing additional operational restrictions.

The constrained solution is not automatically better according
to the original objective.

The feasible region is smaller, so a reduction in the optimal
original objective is mathematically expected.

### Slide 12 — Sensitivity analysis

The sensitivity experiments investigate the additional
constraints individually.

Daily load-change restrictions preserve most of the original
terminal performance.

Even a restriction of 10 percentage points retains approximately
98.27 percent of original performance for Athlete 1 and
97.27 percent for Athlete 2.

However, daily load-change restrictions alone produce negligible
reductions in peak fatigue.

Explicit fatigue ceilings produce larger fatigue reductions
but also reduce terminal performance.

Prescribed recovery days reduce cumulative training load, but
recovery-only schedules may introduce abrupt changes between
consecutive daily loads.

This explains why the three constraints represent different
operational requirements.

### Slide 13 — Trade-off analysis

These figures compare modeled terminal performance and peak
fatigue across the investigated configurations.

The original optimization problem produces high terminal
performance but also permits high accumulated fatigue.

The combined configurations reduce fatigue more substantially
while imposing larger performance costs.

The displayed solutions are observed trade-off points rather
than a mathematically established Pareto frontier.

An important observation is that the fatigue ceilings in the
moderate and strict combined configurations have positive slack.

The recovery and daily load-change restrictions are already
associated with fatigue values below those ceilings.

We cannot quantify every individual constraint interaction
because our experiments are not a complete factorial design.

The final choice of configuration depends on the decision
maker's priorities and acceptable performance-fatigue trade-off.

---

## Part 4 — Discussion and conclusion

Shared presenters

### Slide 14 — Healthcare relevance

The proposed formulation illustrates a potential framework
for supervised exercise and rehabilitation scheduling.

Such applications may require balancing physical improvement
against workload limits and prescribed recovery requirements.

However, our current evidence is entirely simulation-based.

We did not investigate patients, physiological fatigue
measurements, injuries or clinical outcomes.

Therefore, we cannot claim that the proposed schedules prevent
injury or improve patient outcomes.

Clinical application would require appropriate calibration,
validated healthcare-specific constraints and independent
outcome evaluation.

### Slide 15 — Conclusion

Our project successfully implemented and verified the original
fitness-fatigue optimization formulation.

We extended it with additional fatigue-management and
training-schedule restrictions.

All 24 original-problem validation trials and 40 comparative
experiments satisfied their numerical acceptance criteria.

The proposed methodology demonstrates how constrained
optimization can represent additional operational requirements
and quantify the corresponding performance costs.

The individual contributions cover model development,
original baseline optimization and the proposed constrained
optimization methodology.

Thank you.

We welcome your questions.

---

# Oral Defense: Expected Questions and Answers

## Q1. What is the Operations Research problem?

It is a continuous dynamic scheduling and optimal-control
problem in which training load is the decision variable and
fitness and fatigue are dynamic states.

The objective balances terminal modeled performance against
training effort.

## Q2. Why did you select this paper?

It was published in 2025 and provides a mathematical training
optimization framework with a clear objective, state equations,
supplementary simulation data and opportunities for extension.

Its potential relevance to fatigue-aware exercise planning
motivates the healthcare discussion, but it is not itself
a clinically validated healthcare study.

## Q3. What is your research gap?

The original formulation does not explicitly enforce the
three intermediate fatigue and scheduling restrictions
investigated in our project.

Our extension incorporates these restrictions without
replacing the underlying model or objective.

## Q4. What is the difference between OCT and FBSM?

Optimal Control Theory provides the mathematical framework
for optimizing a dynamic system.

FBSM is a numerical algorithm used to solve a particular
optimal-control formulation.

They are not interchangeable terms.

## Q5. What is the difference between FBSM and SLSQP?

FBSM uses forward state simulation and backward adjoint
calculation to update the training control.

SLSQP solves a finite-dimensional constrained optimization
problem using sequential quadratic programming techniques.

Our SLSQP implementation provides analytical gradients and
explicit linear constraints.

## Q6. Why did you not simply use the analytical solution?

The original box-constrained discrete problem has a separable
quadratic objective and can be solved analytically.

However, fatigue and consecutive daily load-change constraints
couple decisions across different training intervals.

The simple componentwise analytical control formula no longer
solves the general extended problem.

## Q7. Why are the equations converted into matrices?

Exact state propagation makes every state an affine function
of the training-load decision vector.

This produces a directly evaluable objective, analytical
gradient and linear constraint representation.

It also avoids repeated approximate integration inside the
optimization algorithm.

## Q8. Why is the proposed discrete problem convex?

The maximization objective has a negative-definite Hessian
because A is positive and all interval durations are positive.

Equivalently, its negative is strictly convex.

All implemented additional constraints are linear and the
training decision variables have finite bounds.

A nonempty feasible region therefore admits a unique global
maximizer.

## Q9. Does SLSQP guarantee that your returned solution is globally optimal?

Strict concavity and convex feasibility establish the
uniqueness of the mathematical global optimum.

Our original box-constrained solutions were independently
verified against an analytical reference.

The additional constrained solutions were independently
checked for feasibility and objective consistency.

We did not construct a separate constrained optimality
certificate for every returned numerical solution.

## Q10. Why is your improved method producing lower performance?

The improvement concerns the ability to enforce additional
operational restrictions.

The new feasible region is a subset of the original one.

Therefore, the maximum achievable original objective cannot
increase when these restrictions are imposed.

Lower performance is a quantified trade-off, not necessarily
an optimization failure.

## Q11. Is SLSQP faster than FBSM?

Not generally.

In our repeated original-problem experiments, FBSM was faster
in seven of eight configurations.

FBSM benefits from the specialized original problem structure.

SLSQP was selected primarily for its explicit constraint
handling.

## Q12. How did you choose the fatigue ceilings?

We used fractions of the theoretical fatigue equilibrium
under constant maximum load.

The reference value is k2 multiplied by tau2 multiplied by
the maximum training load.

The resulting values are 2,000 arbitrary units for Athlete 1
and 1,000 for Athlete 2.

The investigated fractions are 90, 80, 70 and 60 percent.

These are exploratory scenario values, not medical thresholds.

## Q13. Why is fatigue checked throughout the horizon?

Terminal fatigue alone does not characterize intermediate
accumulated fatigue.

A schedule can achieve low terminal fatigue after tapering
while experiencing substantial fatigue earlier in training.

The additional ceiling restricts this intermediate state.

## Q14. Why is checking fatigue at the time nodes sufficient?

Under a constant interval load, the first-order fatigue
state moves monotonically toward its interval equilibrium.

There cannot be an interior maximum greater than both
interval endpoint values.

Checking all time nodes therefore verifies the continuous
fatigue ceiling for the implemented held-control representation.

## Q15. What is the difference between cumulative load and the squared-load penalty?

Cumulative load is the integral of training load.

The objective penalty uses the integral of squared training
load multiplied by the penalty coefficient A.

They are mathematically distinct quantities.

## Q16. What does training efficiency mean?

It is terminal modeled performance divided by cumulative
training load.

It is a numerical ratio and does not establish physiological
or clinical efficiency.

The ratio is undefined when cumulative load is zero.

## Q17. Why are 129 time nodes used for 128 training days?

The grid includes both the initial day-zero node and the
terminal day-128 node.

There are 128 intervals between those nodes.

Only the 128 effective interval controls contribute to state
propagation and the training-load integrals.

## Q18. How do you verify constraint feasibility?

The solver output is independently simulated using the shared
state simulator.

The evaluation functions calculate the maximum violations
of the original bounds, fatigue ceiling, recovery restrictions
and daily load-change restrictions.

The load and fatigue feasibility tolerances are both 1e-6,
expressed in their respective units.

All recorded experimental constraint violations were below
their applicable tolerances.

## Q19. What happens if the problem is infeasible?

The minimum permitted load schedule is checked before
optimization.

Under the implemented model and compatible recovery limits,
this schedule minimizes fatigue and satisfies the daily
load-change restrictions.

If it violates the fatigue ceiling beyond the numerical
tolerance, the solver reports an infeasible problem.

It does not report a fabricated successful solution.

## Q20. Why are some fatigue ceilings not reached?

In combined configurations, the recovery and daily load-change
restrictions can already produce fatigue below the imposed
ceiling.

Such a ceiling has positive slack at the returned solution.

It is not appropriate to attribute the entire observed fatigue
reduction to that ceiling.

## Q21. What is the best constraint configuration?

There is no universally best configuration without specifying
the decision maker's priorities.

Daily-change restrictions preserve most performance but
provide little peak-fatigue reduction.

Stronger fatigue and combined restrictions impose larger
performance costs.

The results allow informed selection between these trade-offs.

## Q22. Why are there 40 comparative scenarios?

There are 20 scenarios for each of the two athlete parameter
sets.

The catalog includes traditional training, original solvers,
fatigue sensitivity, recovery sensitivity, daily-change
sensitivity, combined configurations and penalty sensitivity.

The experiments investigate several meaningful alternatives
rather than a single selected improvement.

## Q23. Why is there one expected test failure?

The original supplementary workbook does not exactly match
the continuous mathematical model under the tested conventions.

The strict expected failure records this unresolved
source-reproduction discrepancy.

It was preserved to make the limitation transparent.

The final suite contains 255 passing tests and one expected
failure, with no unexpected failures.

## Q24. Can this research prove injury prevention?

No.

The model uses simulated states and illustrative parameters.

There are no measured injury events, patient outcomes or
validated physiological fatigue thresholds.

The study demonstrates a mathematical scheduling approach,
not proven injury prevention.

## Q25. What exactly is Member 3's individual contribution?

Member 3 formulated three additional optimization constraints,
implemented the discrete state-response matrices and analytical
objective gradients, developed the constrained SLSQP solver,
implemented independent evaluation and feasibility checks,
validated the original problem against FBSM and analytical
solutions, and executed the comparative and sensitivity
experiments.

The contribution also includes the generated research
figures, numerical evidence and technical documentation.

## Q26. How could the research be improved in future work?

Future work could include:

- Empirical calibration of the mathematical model.
- Healthcare-specific validated restrictions.
- Parameter uncertainty and robust optimization.
- Independent constrained optimality certificates.
- Grid refinement for constrained solutions.
- Joint optimization of recovery-day locations.
- Clinical outcome evaluation.

---

## Core numerical facts to remember

- Training horizon: 128 days.
- Effective daily decision variables: 128.
- Time nodes: 129.
- Source worksheets: 21.
- Simulated source records: 2,709.
- Athlete parameter sets: 2.
- Original validation configurations: 8.
- Repeated validation trials: 24.
- Comparative scenarios: 40.
- Matched comparisons: 36.
- Nested-objective checks: 22.
- Passing regression tests: 255.
- Strict expected failures: 1.
- Member 3 research figures: 9.
- Member 3 individual technical commits: 23.

## Evidence

- [Consolidated manuscript](final_paper.md)
- [Member 1 report](member_1.md)
- [Member 2 report](member_2.md)
- [Member 3 report](member_3.md)
- [Primary numerical results](../results/tables/member_3/primary_results.csv)
- [Solver validation](../results/tables/member_3/solver_validation.csv)
- [Constraint trade-offs](../results/tables/member_3/constraint_tradeoffs.csv)
- [Constraint violations](../results/tables/member_3/constraint_violations.csv)

Main reference:

Yang, Y., and Lin, C.-Y. (2025).
Feasibility of Using Optimal Control Theory and
Training-Performance Model to Design Optimal Training
Programs for Athletes.

DOI: 10.32604/cmes.2025.064459

## Final integration clarification

Continuous supplementary Eq. S25 is evaluated with explicit T=128 days, not the
last midpoint. Corrected daily control RMSE: 0.029280 percentage points for
Athlete 1 and 0.193881 for Athlete 2 (zero lower bound). These are comparisons
between continuous midpoint samples and discrete interval optima. They do not
measure optimizer error, exact workbook reproduction or physiological accuracy.
Production schedules and all main comparative conclusions are unchanged.
