# Verified model and implementation derivations

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

Member 1, 29 November 2026. Exploratory technical work authorized by the integration lead. Instructor approval, healthcare-topic eligibility and the individual/team assessment arrangement remain unconfirmed. Sources are immutable; see `references/SOURCES.md` for provenance.

## Source equation map

The main PDF was read locally and its equation page (PDF page 5, printed page 2771) inspected visually. The supplementary DOCX was inspected through native OMML, retaining numerator/denominator, superscript/subscript and nested min/max structure. This avoids treating flattened equation text as authoritative.

| Quantity | Verified formulation | Exact source |
| --- | --- | --- |
| Fitness dynamics | `df/dt = -f/tau1 + k1*w`, `f(0)=0` | Paper Eq. (5), p. 2771; supplement Eq. (S6) |
| Fatigue dynamics | `du/dt = -u/tau2 + k2*w`, `u(0)=0` | Paper Eq. (6), p. 2771; supplement Eq. (S7) |
| Performance | `p(t)=p(0)+f(t)-u(t)`, source `p(0)=0` | Paper Eq. (8), p. 2771; supplement Eq. (S9) |
| Objective | Maximize `J = f(T)-u(T)-A*integral_0^T w(t)^2 dt` | Paper Eqs. (3)-(4), p. 2770; supplement Eq. (S5) |
| Load bounds | `M1 <= w(t) <= M2` | Paper Eq. (7); supplement Eq. (S8) |
| Hamiltonian | `H=-A*w^2+lambda1*(-f/tau1+k1*w)+lambda2*(-u/tau2+k2*w)` | Paper Eq. (9); supplement Eq. (S17) |
| Interior control condition | `-2*A*w+k1*lambda1+k2*lambda2=0` | Paper Eq. (10); supplement Eq. (S18) |
| Adjoint equations | `lambda1'=lambda1/tau1`, `lambda2'=lambda2/tau2`; terminal values `1,-1` | Paper Eqs. (11)-(12); supplement Eqs. (S20)-(S21) |
| Adjoint solutions | `lambda1=exp((t-T)/tau1)`, `lambda2=-exp((t-T)/tau2)` | Supplement Eq. (S22) |
| Unbounded analytical control | `(k1*exp((t-T)/tau1)-k2*exp((t-T)/tau2))/(2*A)` | Supplement Eqs. (S23)-(S24) |
| Bounded analytical control | `max(M1,min((k1*exp((t-T)/tau1)-k2*exp((t-T)/tau2))/(2*A),M2))` | Supplement Eq. (S25) |

The interior control condition alone does not enforce bounds. Member 2 must use the bounded expression and distinguish continuous analytical control from discretized optimization. These dependencies are documented only: Member 1 implements neither an analytical optimal-control generator nor FBSM.

## Meaning and units

`t` is elapsed training time in days. `T` is the competition time. `w` is the decision variable, training load expressed as percentage points of a conceptual tolerable daily maximum: 100 means 100%, not 1. `f` and `u` are two dynamic states. Fitness represents the aggregate positive contribution of past training and fatigue the aggregate negative contribution. Performance `p` is a dependent output, not a third independent differential equation. All three use arbitrary model units (a.u.). They are not measured physiological quantities in this dataset.

`tau1` and `tau2` are positive time constants in days. A larger time constant means slower decay. `k1` and `k2` are positive response gains. The paper explicitly calls the gains dimensionless (p. 2771). In a dimensional interpretation of these normalized equations, gain converts percent load into a.u./day. We retain the paper's numerical normalization and do not claim independently calibrated physical gain units. Likewise the paper gives numerical values, but no physical unit for `A`. Dimensional bookkeeping would assign it a.u./(percent-point squared day). This is a derived interpretation, not a reported unit.

`A>0` penalizes the integral of squared training load, trading terminal performance against effort. This is different from the **unsquared** cumulative load used in the published tables. No fatigue ceiling, injury probability, recovery constraint or clinical threshold appears in the original problem.

| Parameter | Athlete 1 | Athlete 2 | Source |
| --- | ---: | ---: | --- |
| `tau1` (days) | 25 | 30 | Paper Section 2.3, p. 2772; supplement Section 3 |
| `tau2` (days) | 10 | 5 | Same |
| `k1` (normalized gain) | 1 | 1 | Same |
| `k2` (normalized gain) | 2 | 2 | Same |
| Main horizon `T` (days) | 128 | 128 | Paper Section 2.3 and supplementary scenario description |
| Main OCT `A` | 0.0003 | 0.0003 | Paper p. 2773; supplement Section 3 |
| Main bounds (percent points) | `[0,100]`, `[20,100]`, `[40,100]` | Same | Main and supplementary figures |
| Initial `f,u,p` | 0,0,0 | 0,0,0 | Paper Section 2.3 |

Paper Figures 5-9 also illustrate `A=1,0.1,0.01,0.0001,0.001`; Table 2 gives the last two scenarios with `[0,100]`. The no-OCT comparator is a separate prescribed schedule, not an optimization algorithm. Paper Section 2.3 specifies 100 per day for days 1-120, then a linear taper to 30 over eight days. The workbook loads instead end at 25; their intermediate taper values also differ. Supplement Section 4 supplies four more no-OCT schedules, stored in Sheets 18-21. Exact sheet/settings mappings are in `data/processed/member_1/scenario_catalog.json`.

## Derived state solutions

For either state `x` with time constant `tau`, gain `k` and initial state `x0` at `t0`, integrating the linear differential equation gives

```text
x(t) = exp(-(t-t0)/tau)*x0
       + k*integral_t0^t exp(-(t-s)/tau)*w(s) ds.
```

This is our derivation from paper Eqs. (5)-(6), not an additional numbered source equation. For zero load it reduces to exponential decay. For a constant load `q`,

```text
x(t) = x0*exp(-(t-t0)/tau) + k*q*tau*(1-exp(-(t-t0)/tau)).
```

For an interval of length `h` with a constant load `q`, the same expression propagates `x_i` to `x_(i+1)` exactly. For linear load from `q0` to `q1`, put `z=h/tau`, `phi1=(1-exp(-z))/z`, `phi2=(1-phi1)/z`. Exact propagation is

```text
x_(i+1) = exp(-z)*x_i + k*h*(phi1*q0+phi2*(q1-q0)).
```

The implementation uses `expm1` and Taylor limits for small `z` to avoid cancellation. It has floating-point error but no integration truncation error for the specified constant or linear forcing. Changing a smooth schedule into daily holds introduces **control representation** error even with exact state propagation. Refinement must preserve or explicitly change that representation.

## Generalized initial conditions and mathematical caution

Original reproduction uses zero initial states. The API also supports explicit nonzero finite fitness/fatigue and an additive `performance_offset=c`, so `p(t)=c+f(t)-u(t)` and `p(t0)=c+f0-u0`. If the desired initial performance is `p_initial`, callers set `c=p_initial-f0+u0`. Calling this intercept the initial performance without this adjustment would be incorrect. Nonzero initial states are a documented project generalization, not published experiments.

The supplement's proof describes terminal `f(T),u(T)` as constants because `T` is fixed. Across candidate controls they still depend on `w`, so that sentence is not a sufficient justification. Independently, the convolution solution shows terminal fitness minus fatigue is an affine functional of control. Adding `-A*integral w^2` makes the objective strictly concave for `A>0` on the convex bounded admissible set (uniqueness understood up to equality almost everywhere). This supports the stated bounded formula without adopting the problematic proof wording. It does not prove a particular FBSM implementation converges.
