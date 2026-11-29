# Project overview

## Research problem and objectives

The proposed project asks how an athlete's training load can be scheduled to balance modeled fitness and fatigue and improve performance at a target competition. Understand the published formulation, reproduce its Python baseline, introduce a meaningful approved modification, compare both methods consistently, and write a mini research paper. This is computational reproduction; it is not clinical validation or a real-athlete training recommendation.

## University requirements and unresolved fit

Source: `references/OR Final Project.pdf`, pages 1-2, read before preparing this architecture.

| Statement requirement | Repository response / status |
| --- | --- |
| Each student individually develops a mini research paper on a real healthcare operations problem | Three-member roles are a working proposal; instructor confirmation of collaboration and individual submissions is needed |
| Relevant paper published in 2025 or 2026 | Selected paper is from 2025 |
| Present the paper for review and approval before implementation | Approval is not evidenced; implementation must wait |
| Define healthcare problem, research question, objective and explain OR model | Sports-training / preventive-health framing needs instructor acceptance; do not invent a hospital or patient dataset |
| Implement in Python and reproduce a baseline | Planned only |
| Meaningful modification and indicator-based comparison | Planned; team must choose the modification and solver |
| Discuss OR and healthcare perspectives and demonstrate individual contribution | Record contributions and discuss limitations without claiming health benefits were measured |
| Submit mini paper, Python source code, main reference paper | Reference saved; code and report remain future work |
| Regular follow-up contributes to evaluation | Maintain dated progress and contribution records during later work |
| Final submission week 11, 28/12/2026 | Deadline recorded as 28 December 2026 |

Documentation and file organization are authorized now. Implementation requires instructor/reference eligibility confirmation and separate user authorization. No instructor approval is assumed.

## Original method: verified source description

Main source: Yang and Lin (2025), `references/Yang_Lin_2025.pdf`, Sections 2.1-2.3 and Eqs. (2)-(12); publisher HTML: https://www.techscience.com/CMES/v143n3/62812/html.

The method combines a Fitness-Fatigue training-performance model with optimal control. Training load drives two decay-and-response states; performance is their difference plus initial performance. The objective rewards terminal fitness, penalizes terminal fatigue and the integral of squared load. The original numerical method is FBSM. These are source descriptions, not implemented results. Supplementary Section 2 contains an analytical optimal-control expression (S25) for later validation.

### Mathematical overview, not implementation

The source uses `f` for fitness, `u` for fatigue, `w` for load and `p` for performance:

```text
f'(t) = -f(t)/tau1 + k1*w(t)
u'(t) = -u(t)/tau2 + k2*w(t)
p(t) = p(0) + f(t) - u(t)
maximize f(T) - u(T) - A * integral_0^T w(t)^2 dt
subject to M1 <= w(t) <= M2
```

This transcription follows paper Eqs. (4)-(8); Member 1 must cross-check original equation typography, units, and initial conditions before coding. No numerical scheme or Python interface is established by these equations. In code prefer `fatigue` and `training_load` to avoid confusing fatigue `u` with the control.

Paper Section 2.3 reports a 128-day horizon, zero initial states, a main parameter tuple `(tau1, tau2, k1, k2) = (25, 10, 1, 2)`, and another tuple `(30, 5, 1, 2)` in the supplement. The main OCT scenarios use `A=0.0003`, upper load bound 100, and lower bounds 0, 20, or 40. These are published settings, not calibrated athlete measurements or approved project defaults. Days are used for time constants; load is percent of a conceptual tolerable daily maximum, and states are in arbitrary units. The no-OCT reference program is a separate comparator, not the FBSM algorithm itself.

## Data purpose and verified structure

`data/raw/Supplementary data.xlsx` contains 21 sheets named `Sheet 1` through `Sheet 21`. Direct inspection of the workbook XML verified row 1 descriptions, row 3 headers and numerical trajectories beginning at row 4. Different sheets hold full trajectories, load-only trajectories, or performance/load pairs. Titles map them to main and supplementary figures/tables. The publisher calls these raw data, but they are simulation results, not measured athlete records. See `docs/DATA_INVENTORY.md` for each sheet and inspection limits.

The supplementary DOCX has four sections: measurement background, optimal-control proof and analytical expression, alternate-parameter simulations, and extra no-OCT comparisons. Native Word math (OMML) requires equation-aware reading; ordinary Word-text extraction omits it and flat math text can lose mathematical structure. No preprocessing or normalized dataset has been generated.

The original efficiency coefficient is terminal performance divided by cumulative unsquared training load (paper Table 1). For zero cumulative load, report the coefficient as undefined (`None` in Python and null/blank with an explicit status in exports), never zero or infinity. Near-zero tolerances and quadrature remain pending. See `docs/INTEGRATION.md` for the provisional metric/result contract.

Confirmed source facts and pending team choices are recorded in `docs/DECISIONS.md`; completed setup checks and member milestones are tracked in `docs/PROGRESS.md`. Neither file grants implementation approval.

## Deliverables and phases

1. **Setup (current):** source originals, provenance, module placeholders, roles, draft interfaces and approval questions.
2. **Prerequisite review:** present reference, confirm healthcare fit and individual contribution arrangement, then obtain user authorization for implementation.
3. **Member 1:** verify source equations and data conventions, prepare the shared model and documented data mapping.
4. **Member 2:** reproduce no-OCT and original FBSM scenarios; compare to workbook and analytical control; investigate discrepancies.
5. **Member 3:** after team confirmation, implement the improvement and compare using common model/numerical settings and an explicit approved record of intentional objective/constraint differences.
6. **Integration and writing:** run agreed checks, produce reproducible figures/tables and complete mini paper(s), source code and individual contribution evidence.

## Known limitations and decisions

- No model, algorithm, numerical validation or experiments have run locally.
- Source-file integrity is verified separately from scientific correctness.
- Day-zero loads, daily-vs-continuous control interpretation, tiny bound discrepancies, the paper/workbook taper-end mismatch (30 versus 25), quadrature, and FBSM numerical details need a documented reproduction decision. Do not silently correct originals.
- All function signatures, data-grid conventions, tolerances and output schemas in `docs/INTEGRATION.md` are provisional.
- No improvement, fatigue threshold, recovery rule, weekly cap, or solver is selected. SLSQP is a candidate only; changing a solver alone may not be a meaningful research contribution.
- The paper's simulations do not establish real-world injury reduction, physiological validity, or healthcare effectiveness.
- The simple dependency list has not been installed or version-tested. Actual reproducibility requires recording the later tested environment.
