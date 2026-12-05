# Code review guide: core and bonus

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

## The project in one minute

Choose daily training loads to balance modeled fitness and fatigue at a fixed
competition date. The core implements the paper's linear dynamics, traditional
schedule and effort-penalized FBSM optimization. Constrained SLSQP adds fatigue,
recovery and daily-change restrictions. The optional bonus studies preferences,
parameter uncertainty, unexpected execution changes and approximate optimizer
surrogates. All outcomes remain synthetic model results.

## Repository map

```text
src/model.py                 exact shared simulator
src/baseline.py              prescribed schedule and FBSM
src/improvement.py           affine matrices, gradient, constrained SLSQP
src/evaluation.py            original J, metrics, independent feasibility
src/data_loader.py           immutable publisher workbook and provenance
src/bonus/common.py          simple adapters and previous-load boundary solver
src/bonus/multi_objective.py two LPs per fatigue ceiling and dominance filtering
src/bonus/robust.py          one common schedule, finite-scenario max-min J
src/bonus/rolling_horizon.py observed daily execution and remaining-horizon plans
src/bonus/ai_surrogate.py    synthetic labels, Ridge/MLP, repair and local inference
scripts/bonus_analysis.py    reproducible Pareto/robust/adaptive experiments
scripts/train_surrogate.py  dataset, training, held-out evaluation and timing
app.py                      local Streamlit interface to these functions
tests/                      core and bonus regression/integration tests
data/raw/                   unchanged publisher simulation workbook
data/processed/bonus/       synthetic complete-scenario labels and manifests
results/tables/bonus/       experiment outcomes and verification evidence
results/figures/bonus/      scientific plots, PNG and SVG
results/models/bonus/       trusted locally trained model
report/bonus.md             standalone bonus research discussion
```

`references/`, core result folders, existing exports and the core submission ZIP
are protected. `requirements-member1-lock.txt` remains the core dependency lock;
`requirements-bonus.txt` pins additional packages. No database, Docker, real
wearable integration or external service is needed.

## How equations become code

For a held load q over interval h, either state has the exact transition
\[
x_{i+1}=e^{-h/\tau}x_i+k\tau(1-e^{-h/\tau})q_i.
\]
`src/model.py::simulate` evaluates these transitions. The optimization builder
applies their linear response to every possible daily decision, producing F/U.
Initial-state effects are offsets, not additional decision variables.

For the original problem:
\[
J=c+g^Tw-A\sum_i h_iw_i^2,\qquad \nabla J=g-2A(h\odot w).
\]
`src/improvement.py::objective_value_and_gradient` returns that scalar and
gradient. Fatigue constraints are `U @ w <= cap - fatigue_offset`. Recovery days
change individual upper bounds. Daily changes use rows for both signs of
`w[i+1]-w[i]`. These are linear restrictions. For A>0, J is strictly concave.

Example of the actual reuse boundary:

```python
problem = build_problem(config)  # Calls the unchanged core builder.
value, gradient = objective_value_and_gradient(problem, interval_load)
trajectory, metrics = evaluate_schedule(config, interval_load)
```

The simulator and evaluator use different computational paths from the optimizer's
affine objective. Agreement checks detect indexing or coefficient mistakes.
For held controls, each state is monotone within an interval toward its constant
equilibrium, so checking fatigue at interval endpoints includes its continuous
peak. This statement does not extend to arbitrary nonlinear models.

## Important functions and contracts

| Function | Inputs | Output and responsibility |
| --- | --- | --- |
| `src/model.py::simulate` | Time, nodal loads, parameters, initial state, settings | Fitness/fatigue/performance arrays and normalized metadata |
| `src/baseline.py::traditional_training_load` | Exact 0..128 daily grid | Source-prescribed 129-value schedule, 128 effective intervals |
| `src/baseline.py::solve_fbsm` | Model, J, bounds, numerical options | Original discrete-adjoint optimization result, status and diagnostics |
| `src/improvement.py::build_discrete_problem` | Core configuration | Exact state matrices, offsets, linear inequalities and interval bounds |
| `src/improvement.py::solve_improved` | Core configuration plus options | Constrained SLSQP result with separate solver/feasibility checks |
| `src/evaluation.py::summarize` | Simulated trajectory, objective, restrictions | Original J, performance, fatigue, exposure, efficiency and violations |
| `src/bonus/common.py::solve_nominal` | Configuration, optional n-load initial guess | Calls the unchanged core solver; no new objective |
| `src/bonus/common.py::solve_with_previous_load` | Remaining configuration and previous actual load | Adds the first-day boundary using core matrices, LP feasibility and SLSQP |
| `src/bonus/multi_objective.py::solve_epsilon` | Configuration, fatigue cap | Pure-performance LP and minimum-peak tie-break, not J maximization |
| `src/bonus/multi_objective.py::pareto_frontier` | Configuration and ceiling grid | Attempted results, nondominated sample and illustrative selections |
| `src/bonus/robust.py::solve_robust` | Configuration and named parameter scenarios | One common robust schedule and independently simulated outcomes |
| `src/bonus/rolling_horizon.py::execute_training` | Original configuration, daily disturbance rules, adaptive flag | Actual execution, replan log, complete/prefix metrics and failure status |
| `src/bonus/ai_surrogate.py::generate_dataset` | Count, random seed, optional stress flag | Valid complete-scenario labels plus rejected-case records |
| `src/bonus/ai_surrogate.py::train_models` | Feature/target matrices and disjoint scenario splits | Train-only preprocessing and validation-selected Ridge/MLP bundle |
| `src/bonus/ai_surrogate.py::repair_schedule` | Configuration and predicted n-load vector | L1-nearest feasible schedule; a separate LP stage |
| `app.py::run_method` | Configuration, selected method, optional disturbance/model digest | Cached explicit-run backend result, comparison tables and extra views |

## Execution flows and pseudocode

### Core original FBSM

```text
initialize the effective interval loads
repeat:
    simulate states forward exactly
    propagate discrete adjoints backward
    calculate projected candidate controls from the Hamiltonian derivative
    relax toward candidate and check the declared residual
simulate and evaluate the returned schedule; retain convergence status
```

The discrete update is consistent with exact held controls. It is not a claim
to reproduce the publisher's undocumented internal numerical grid.

### Core constrained SLSQP

```text
build exact affine model and linear restrictions
check feasibility and prepare a feasible initial point
minimize -J using the analytical gradient and scaled variables
simulate the candidate independently and check original-unit violations
accept only when numerical and feasibility conditions pass
```

### Pure-performance Pareto LP

```text
for each fatigue ceiling epsilon:
    maximize g @ w under fixed scheduling restrictions and that ceiling
    minimize peak z while retaining the maximum performance to tolerance
    independently simulate and record actual fatigue, performance and original J
remove duplicate/dominated sampled outcomes
select endpoints and the nearest normalized sampled ideal point
```

The second LP uses `fatigue_offset + U @ w <= z`, not only the original cap.
That is why a plateau point reports its actual minimum peak rather than the
arbitrarily larger imposed ceiling.

### Robust epigraph SLSQP

```text
build one core problem for each uncertainty scenario
intersect all scenario-wise restrictions on the same w
find a feasible starting schedule
maximize z with z <= J_s(w) for every scenario s
simulate exactly the same returned w in every scenario
record worst objective, worst performance, feasibility and nominal cost
```

Scaled variables are `x=w/100` and `q=z/100`. The nonlinear inequality is
`J_s(100*x)/100 - q >= 0`; its gradient is `[gradient_J_s, -1]`.
Do not introduce separate daily-decision vectors for different scenarios.

### Rolling horizon

```text
obtain the initial constrained plan
for each original calendar day:
    if later than day 1:
        build remaining grid and translate recovery indices
        impose the boundary from the previous actual load
        re-optimize without future disturbance information
        stop explicitly if no accepted plan exists
    observe only today's disturbance and execute today's actual load
    update both states with the exact shared simulator
evaluate the entire executed schedule; distinguish full outcomes from prefixes
```

When i days are complete, original recovery day d becomes local day d-i if
d>i. The new first decision obeys `previous_actual-D <= w[0] <= previous_actual+D`.
The original competition node is never shifted. Past effort adds a constant to
the full objective and does not change the remaining argmax.

### Synthetic surrogate and validated warm start

```text
sample hypothetical complete configurations with a fixed seed
solve each with SLSQP; retain only independently feasible converged labels
split whole scenarios into train, validation and test
fit input scaling and Ridge/MLP on train only
select among five small candidates using validation only
freeze choices; evaluate raw bounded-link test predictions
solve a separately reported nearest-feasible L1 repair LP
use repaired predictions as initial guesses for unchanged SLSQP
time feature construction + prediction + repair + solve against cold SLSQP
```

The target is a 128-value schedule. It is not a fatigue label, diagnosis or
future wearable observation. Model output decoding uses a bounded sigmoid
link. Scheduling restrictions still require independent checking.

## Twenty-five likely review questions

1. **What is the decision variable?** One daily load for each effective training
   interval, expressed in percentage points.
2. **Why are there 129 values in a trajectory?** There are 129 state nodes but
   only 128 intervals. The last load repeats the previous value for bookkeeping.
3. **Why exact propagation?** The held-input linear ODE has a closed-form
   transition, so there is no ODE step truncation error for that convention.
4. **What did the paper contribute?** The model, original objective and bounded
   optimal-control formulation solved numerically through FBSM.
5. **What did the core project add?** Explicit fatigue, recovery and consecutive
   load-change restrictions, SLSQP and matched comparative evaluation.
6. **Why is FBSM not the same as SLSQP?** FBSM uses forward states and backward
   adjoints; SLSQP solves the finite constrained program using gradients.
7. **What does A mean?** It weights squared training effort. It does not directly
   penalize unsquared cumulative load or define a clinical fatigue threshold.
8. **Why can J be optimized globally in principle?** It is strictly concave for
   A>0 on a convex feasible set. Numerical acceptance is still checked explicitly.
9. **Why is the Pareto solver an LP?** Pure terminal performance and held-input
   states are affine in w; all selected restrictions are linear.
10. **Why two LPs per ceiling?** A primary performance optimum may have different
    peak-fatigue values. The second stage minimizes peak at that performance.
11. **Is the balanced point universally best?** No. It reflects a documented
    normalized-distance preference among sampled nondominated points.
12. **Why is original J still shown for Pareto points?** It makes the cost of
    changing the objective visible. Higher pure performance need not mean higher J.
13. **What makes the robust schedule robust?** The same daily loads satisfy all
    tested scenarios and maximize their minimum J, rather than being reoptimized
    separately after learning the true parameter.
14. **Why is the absolute cap fixed across scenarios?** Otherwise changing tau2
    would silently change the policy being compared as well as the physiology.
15. **Why does the slow-recovery scenario dominate here?** For nonnegative
    forcing it produces more fatigue. This ordered three-scenario example is
    simpler than a setting where different scenarios dominate different schedules.
16. **Does robust always improve worst-case performance?** No. It enforces
    tested feasibility and optimizes worst J; performance and nominal J can fall.
17. **How does rolling optimization preserve memory?** Each exact state update
    becomes the next initial fitness/fatigue, with the same performance offset.
18. **How is future information avoided?** The planner receives the remaining
    model, current state and previous actual load, never the disturbance dictionary.
19. **What happens after an infeasible disturbance?** The trial stops and records
    its executed prefix. There is no invented competition-day result or hidden relaxation.
20. **Why can the adaptive whole schedule remain infeasible?** A disturbance may
    already have violated a rule. Adaptation can prevent additional future violations
    but cannot erase executed history.
21. **Why split by scenario instead of day?** Days from one optimized schedule
    are highly related. Splitting them across train/test would leak scenario information.
22. **What does the neural network predict?** A synthetic constrained optimizer's
    128 daily loads from eight hypothetical configuration inputs.
23. **Why not deploy the raw prediction?** All recorded raw test predictions
    violate at least one scheduling restriction. A bounded output is not full feasibility.
24. **What is included in AI-assisted timing?** Feature construction, inference,
    L1 repair and final SLSQP. Offline generation and training costs are reported separately.
25. **What does successful testing not prove?** Exact publisher-workbook
    reproduction, real-athlete physiological validity, clinical benefit, academic
    approval or permission for joint submission.

## Live demonstration in a short discussion

Install requirements and train the model before the session. Do not generate
180 labels during the ten-minute presentation. Start:

```powershell
python -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

1. Run default constrained SLSQP and identify the effective decisions and metrics.
2. Show one Pareto result and explain pure performance versus original J.
3. Show robust nominal/scenario rows and the fixed absolute fatigue ceiling.
4. Show an adaptive missed-day example, including the irreversible event violation.
5. Switch from raw AI to AI-assisted output and compare feasibility.
6. Download one trajectory CSV. Use the archived figures if live execution fails.

Run all tests with `python -m pytest -p no:cacheprovider -ra`. To run the core
suite without optional bonus dependencies, use
`python -m pytest --ignore-glob=tests/test_bonus_*.py`. The documented strict
source-reproduction xfail must remain. The current combined check is recorded
in `results/tables/bonus/bonus_validation.json`.

Do not regenerate the existing consolidated manuscript, presentation or core
submission package until the owner reviews these actual bonus results. The
future deck outline in `docs/BONUS_GUIDE.md` is at most ten slides total.
