# Team 4 presentation guide

11 main slides, 600 seconds total. Two optional backup slides are excluded from the main PDF. Speaker assignments below are delivery suggestions; bonus authorship remains joint.

Navigation: arrows / Page Up–Down / Space; N notes, A appendix, O overview, T theme, F fullscreen, Home/End. Open Presentation.html directly after extraction; no server or network is needed. HTML is the primary editable presentation. The PPTX uses full-slide images for visual fidelity; edit content in the HTML builder and re-export.

Suggested rehearsal allocation (presentation duties, not new research ownership): Ahmed Hassan Bahr speaks slides 1–3 and 10 plus 25 seconds of slide 11 (200 s); Ahmed Attay Kamal speaks slides 4, 7–8 plus the other 25 seconds of slide 11 (195 s); Ali Mahmoud Ahmed speaks slides 5–6 and 9 (205 s). The joint-work slides retain Team 4 badges. Keep live interaction optional; use the actual screenshot if time is tight.

## 1. Optimal training load & fatigue management

Team 4 · 25 seconds

Introduce the approved project and all three students. The question is how to enforce practical training restrictions and quantify their costs. Approval concerns the academic topic and reference, not clinical efficacy.

## 2. The problem, the reference, the gap

Ahmed Hassan Bahr · 45 seconds

Explain the fitness versus fatigue tension. The reference uses optimal control but lacks our explicit intermediate scheduling restrictions. Healthcare relevance is methodological and prospective; there are no patient outcomes.

## 3. One model, two simulated athletes

Ahmed Hassan Bahr · 60 seconds

Fitness decays more slowly than fatigue. Performance is their difference. J also subtracts squared effort, so terminal performance and objective are different. Terminal stored load is bookkeeping. Neither source is observed athlete data.

## 4. Original method: traditional training and FBSM

Ahmed Attay Kamal · 55 seconds

Describe the two baselines. FBSM implements the original OCT problem consistently on the daily grid. Our independent analytical optimum prevents relying only on solver agreement. Explain the published taper discrepancy and preserved expected failure.

## 5. The main improvement: three explicit constraints

Ali Mahmoud Ahmed · 60 seconds

This is the main meaningful improvement beyond changing solvers. Explain the three operational requirements. Exact state matrices make restrictions linear in controls; SLSQP handles the shared objective and restrictions. We verify raw violations independently.

## 6. Core results: less fatigue has a performance cost

Ali Mahmoud Ahmed · 70 seconds

Read the actual schedules and fatigue curves. Moderate constraints reduce cumulative load by 25.92 and 27.28 percent as well. Performance and J are sacrificed. Daily smoothing alone preserves performance but barely reduces fatigue. FBSM is usually faster on the original problem.

## 7. Preferences and uncertainty: two different questions

Team 4 · 65 seconds

These extensions answer distinct questions. Pareto choices trade fatigue for terminal performance with a changed objective. Robust optimization retains J and protects a common schedule across three hypothetical scenarios. Athlete 1 worst J improves from 291.411 to 304.880, whereas Athlete 2 drops from 1151.431 to 1074.474; its nominal schedule was infeasible.

## 8. Adapt the future; preserve the actual past

Team 4 · 50 seconds

Fixed and adaptive methods receive the same unannounced events. State memory, calendar and previous actual load are preserved. There are zero new violations on undisturbed adaptive days, but an exogenous violation remains in the past. Load 95 before a recovery limit 20 conflicts with a ramp limit 30: stop rather than silently relax.

## 9. AI helps initialize; SLSQP still validates the answer

Team 4 · 75 seconds

The data describe optimizer solutions, not physiological observations. Raw predictions are fast but all violate scheduling restrictions. LP repair makes predictions feasible; final SLSQP recovers the optimum. Final MAE is 0.000009 pp. The mean time reduction is 12.96 percent including repair. Ridge is competitive and raw OOD models fail. Preparation needs roughly 1650 similar queries to amortize optimistically.

## 10. A working local decision-support dashboard

Team 4 · 45 seconds

Show the actual screenshot rather than a conceptual mockup. A live demonstration is optional within the time limit. The application exposes feasibility and solver outcomes; unsupported configurations report errors. Outputs are research simulations, not athlete-specific advice.

## 11. Verified methods, explicit limits, clear contributions

Team 4 · 50 seconds

Conclude that constraints make the problem operationally richer, with explicit costs. Name documented individual contributions; joint bonus work does not invent additional personal roles. The recorded expected failure transparently limits exact publisher reproduction. Thank the audience and invite questions.

## 12. Backup: primary numerical comparison

Ali Mahmoud Ahmed · optional backup

Use only if asked for exact primary numbers. Full tables and feasibility residuals are supplied in Source_Code/results/tables.

## 13. Backup: sources, code and reproducibility

Team 4 · optional backup

Explain the repository pipeline and licensed-input bootstrap if asked. The new package is portable and uses relative paths. The preserved expected failure is a source reproduction limit, not a suppressed optimizer failure.

