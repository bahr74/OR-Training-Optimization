# Decision record

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

## Current bonus authorization — 4 December 2026

The owner explicitly authorized the five bonus extensions on `final-review-bonus`.
Owner: integration lead. Source: user's Final Bonus Implementation brief.
The core baseline is commit `3f73f60`; the peeled annotated `v1.0-core` tag
matches it. No Git mutation or external submission is authorized.

| ID | Decision and rationale | Evidence / affected modules |
| --- | --- | --- |
| B1 | Preserve all five production modules, original sources, core tables/figures, exports and existing core submission ZIP. | Before-work SHA-256 snapshot under ignored `tmp/bonus_implementation/`; final check in bonus validation evidence. |
| B2 | Use pure-performance epsilon-constraint LP, then minimize peak fatigue lexicographically. Report J separately. | `src/bonus/multi_objective.py`; 25 ceilings per athlete, dominance/duplicate filtering with 1e-6 a.u. tolerances. Sampled frontier, not an assertion that every continuous frontier point was enumerated. |
| B3 | Finite-scenario robust max-min J uses one load vector, +/-20% hypothetical tau2 and a fixed absolute fatigue cap. | `src/bonus/robust.py`; every scenario independently simulated; nominal infeasibility remains visible. Scenario-specific references test the ordered worst-case endpoint. |
| B4 | Rolling horizon keeps the original competition date, actual states, calendar recovery days and previous actual-load boundary. | `src/bonus/rolling_horizon.py`; small boundary helper in `src/bonus/common.py`. Stop on failed replanning; retain partial execution and irreversible violations. |
| B5 | Generate synthetic complete-scenario SLSQP labels, split 70/15/15, fit train-only scaling, select small Ridge/MLP models on validation only. | `src/bonus/ai_surrogate.py`, `scripts/train_surrogate.py`. Raw bounded-link outputs are evaluated before explicit L1 LP repair and numerical warm-start optimization. No physiological prediction claim. |
| B6 | One local Streamlit dashboard; explicit runs, cached results/models, supported schemas and visible failures. | `app.py`; no wearable integration, forecasting service, database or deployment. |
| B7 | Core presentation, manuscript exports and submission ZIP remain untouched pending bonus-results review. | Only `report/bonus.md` and a maximum-ten-slide content outline are prepared. Academic and team approvals remain unconfirmed. |

Detailed outcomes, limitations and actual validation appear in `docs/BONUS_GUIDE.md`
and `report/bonus.md`. Earlier records below describe the core-only checkpoint.

## Current final integration status — 4 December 2026

All three technical contributions are implemented and integrated. Work remains
on `final-review-bonus`; no branch switch, staging, commit, push or merge is
authorized for this finalization. The shared simulator, original FBSM and
constrained SLSQP retain their established mathematical contracts.

Final integration corrects only the analytical continuous-reference horizon in
Member 2 diagnostics, adds nine targeted regression cases, refreshes affected
evidence and interpretations, improves figure typography, documents immutable
source bootstrapping and prepares the local submission archive. Verification
evidence is recorded in `docs/FINAL_VALIDATION.md`.

Instructor/reference approval before implementation, healthcare-topic eligibility,
team acceptance of exploratory constraint thresholds and the individual/team
submission arrangement remain unconfirmed. No physiological validation exists.
Technical integration acceptance does not supply any of these human decisions.

| Final integration decision | Status and evidence |
| --- | --- |
| C31: Explicit analytical horizon | Implemented by final integration lead in `scripts/member_2_analysis.py`; S25 evaluated at fixed T independently of sample points; production solvers unchanged. User authorization: final integration request, 4 December 2026. |
| C32: Immutable source bootstrap | `scripts/prepare_sources.py` verifies five recorded hashes and ZIP members; only the missing archive is downloaded on explicit CLI request. Owner: final integration lead; provenance: `references/SOURCES.md`. |
| C33: Local package | Mandatory paper/code/reference distinguished from optional presentation/editable exports; no upload and no new research scope. Owner: final integration lead; university statement remains authoritative. |
| C34: Readability and verification | Plot font sizes increased; data and formulations preserved. 255 passed tests, one strict xfail; 40 scenarios, 24 trials, 36 comparisons and 22 nested checks passed. Owner: final integration lead; evidence: `docs/FINAL_VALIDATION.md`. |

## Historical records through 2 December 2026

The entries below retain their original dates and describe status at those dates.
Statements about unimplemented members, former branches or pending technical
reviews are historical and are superseded by the current status above.


Updated 30 November 2026 by Member 1 / integration lead. Source facts, technical choices and academic approvals are distinct. Member 1's and Member 2's exploratory technical scopes are authorized separately; neither authorization supersedes academic approval requirements. All paths in code spans are relative to the repository root.

## Historical confirmed facts and decisions

| ID | Status and decision | Rationale / evidence | Owner and affected callers |
| --- | --- | --- | --- |
| C1 | Confirmed: OCT is the original methodology; FBSM is its numerical optimization algorithm. | Paper Section 2.2. | Members 1-2 |
| C2 | Verified equations and signs; model/analytical-control dependency map complete. | `docs/MODEL_MATHEMATICS.md`; PDF equation layout and native OMML inspected. | Member 1; Members 2-3 consume shared model |
| C3 | Both published parameter sets, main A, bounds, horizon and zero conditions verified. | Paper Section 2.3; supplementary Sections 3-4. No physiological calibration claimed. | Member 1 |
| C4 | Confirmed: all 21 source sheets contain simulated outputs; originals immutable. | Full audit, source descriptions and before/after hashes in run manifest. | Member 1 |
| C5 | Retained: efficiency is terminal performance / unsquared cumulative load; zero denominator gives None and explicit undefined status. | Paper Table 1, supplementary Tables S1-S2; Member 2's analysis reports this metric locally. Reusable evaluation implementation remains Member 3. | Member 3 with Member 2 |
| C6 | Architecture retained; small `src/data_loader.py` and `scripts/member_1_analysis.py` added. | User explicitly allowed a separate reader and requested reproducible execution; keeps equations independent of I/O/plotting. No frameworks. | Member 1; data callers Members 2-3 |
| C7 | Retained source archive/cleanup policy. | Original ZIP retained and ignored by exact path; prior setup removed only verified empty nested directories. Existing root reused. | Integration lead |
| C8 | Member 1 implementation, local venv/necessary dependencies, tests, fixed-schedule experiments and shared documentation authorized. Git mutations and other members' optimization implementations remain unauthorized. | Current explicit user request, 29 November 2026; active branch verified `member-1-model`. | Member 1 |
| C9 | University requires individual healthcare work, approved recent reference and individual meaningful contribution; deadline 28 December 2026. | `references/OR Final Project.pdf`, pp. 1-2, read locally. No academic approval inferred. | Integration lead |
| C10 | Selected: exact propagation of continuous model with explicit left/right/linear nodal control. Recommended future optimizer convention exact/left; source primary comparison exact/right. | Independent analytical and DOP853 checks; twelve-method source investigation. No single convention reproduces all source states. | Member 1 technical v1; Members 2-3 must use matching settings in comparisons |
| C11 | Implemented API v1: existing simulate signature, explicit units/settings, five trajectory arrays plus metadata. Generalized performance offset is an intercept. | User authorized API finalization; mathematical semantics in `docs/INTEGRATION.md`. Member 2's baseline is the first implemented dependent solver; Member 3's solver/evaluation are not implemented. | Integration lead; all callers |
| C12 | Source processing normalizes names only; 17-digit CSV, missing states preserved, stable sheet-specific IDs and row/cell provenance. | Full 21-sheet analysis and round-trip tests. | Member 1 |
| C13 | Mathematical atol 1e-9 a.u.; discrete source/identity audit atol 1e-8 a.u.; no loose full-source reproduction tolerance. | Scale/roundoff rationale in `docs/NUMERICAL_VALIDATION.md`; actual errors far below mathematical tolerance. One strict source-comparison xfail retained. | Member 1; future solvers need separate tolerances |
| C14 | Load integrals must match forcing: exact constant/linear interval formulas; simulator settings exclude evaluation/optimizer tolerances. | Separation of pure state model from evaluation. Exact squared integral differs from trapezoid of squared nodes for linear controls. | Member 1 specification; Member 3 to implement/coordinate |
| C15 | Installed environment is local `.venv`; necessary subset only, no Jupyter. | Actual versions in lock and manifest; package imports and tests executed. PyMuPDF 1.26.6 used for source inspection only. | Member 1 |
| C16 | Final primary team configuration: daily 0..128 grid, 129 nodes/128 left-held interval loads, zero original initial state, exact propagation; copy the final bookkeeping load. | Finalization review; explicit configuration and rationale in integration/handoff. Same convention required for both optimizers unless an experimental change is explicitly approved. | Member 1 / lead |
| C17 | Member 1 technical completion accepted independently of exact published-result reproduction. | Current user finalization criteria; independent tests and data/contract review. Expected reproduction failure remains separate and unchanged in tolerance. | Member 1 / lead |
| C18 | Member 2 exploratory technical implementation separately authorized and completed; this is not academic approval. | User's explicit Member 2 request, 30 November 2026. `src/baseline.py`, Member 2 tests, analysis artifacts, run manifest and `report/member_2.md`. Instructor reference approval, healthcare fit and individual/team arrangement remain unconfirmed. | Member 2; integration review pending |

## Pending decisions and research limitations

| ID | Status | Evidence or decision still needed | Owner / effect |
| --- | --- | --- | --- |
| P1 | Academic eligibility/approval unresolved. | Instructor reference approval, sports-training healthcare fit and individual/team submission arrangement. User authorized Member 1 and Member 2 exploratory work despite these gaps. | Lead; blocks claims of approved academic submission |
| P2 | Member 1 authorization resolved by C8. Member 2 original baseline/FBSM work is separately authorized by C18; Member 3's improvement and final comparative optimization remain unauthorized. | Explicit scope and implementation status recorded separately; this does not approve academic prerequisites. | Members 2-3 |
| P3 | Equation transcription resolved; continuous mathematical implementation verified. | Supplement proof wording about terminal values being constants is insufficient across controls; independent affine-terminal/strict-concavity reasoning is documented. Member 2's numerical convergence evidence is separately recorded in P5. | Member 1; equation proof only |
| P4 | Publisher's exact internal numerical convention unresolved. | Source code/clarification or further evidence; residual OCT shift/interpolation mismatch and traditional inconsistency remain. | Members 1-2; full source reproduction incomplete |
| P5 | Resolved for Member 2's implemented daily-grid baseline. | Exact shared state propagation and left-held interval controls; discrete adjoint; projected control update; relaxation 0.5; initial control 50%; absolute tolerance 1e-6 over maximum fixed-point, state and adjoint changes; maximum 500 iterations; final node copies the last effective control. Nonconverged runs report status and last iterate. Details and outputs are in `docs/MEMBER_2.md`, `report/member_2.md` and the run manifest. This is not a claim of reproducing undocumented publisher internals. | Member 2; integration review pending |
| P6 | Partly resolved. Member 2's original bounds are enforced by projection and its stopping rule/max iterations are explicit. Member 3 evaluation feasibility and any near-zero efficiency policy remain pending. | Member 2 reports measured bound violations; no tolerance is inferred from source residuals. Do not introduce an efficiency threshold without explicit rationale. | Members 2-3 |
| P7 | Shared model/data API is implemented. Member 2 baseline consumes it; integration review remains pending. | Member 2 keeps the shared `solve_fbsm` signature, units, grid and output contract. No blanket approval of future Member 3 optimizer/evaluation signatures. | Lead and Members 2-3 |
| P8 | Improvement unselected. | Team confirmation of actual mathematical modification, units/limits, solver and contribution rationale. SLSQP, fatigue ceilings, recovery and load budgets remain candidates. | Member 3 and team |
| P9 | Final comparison plan pending. | Approved common settings and intentional objective/constraint differences; validated baseline. | Members 2-3 with lead |
| P10 | Runtime preparation resolved for Member 1; Member 2 used the existing local environment and recorded tested versions. | Broader notebook/Member 3 solver dependencies require later need-based verification. | Members 1-2 |
| P11 | Resolved: quantified reproduction limitations accepted for Member 1 technical completion. | Current finalization request explicitly states exact workbook agreement is not mandatory if mathematics is correct, discrepancies are documented and comparisons use consistent conventions. This does not confirm exact reproduction or academic approval. | Lead, 29 November 2026 |

## Source discrepancies retained unchanged

| ID | Verified evidence | Disposition |
| --- | --- | --- |
| S1 | Paper taper ends at 30; traditional stored loads end at 25 and intermediate values also differ. Fatigue implies paper taper, fitness disagrees in final three days. | No source repairs. Implied loads table records that no common impulse forcing explains both states there. |
| S2 | All day-zero loads zero, including positive-minimum cases. | Preserve source placeholders; explicit right-held source comparison ignores first load for propagation. Original intent remains unverified. |
| S3 | Lower-bound residuals about 0.00015259 / 0.00030518 percentage points after day zero; no upper-bound excess. | Retain and report; no clipping or automatic solver tolerance. |
| S4 | Traditional first-day states 100/200 and extra no-OCT states agree with daily impulses. | Continuous and discrete models remain separate. Extra no-OCT states reproduce below 8e-12 a.u.; traditional final days do not. |
| S5 | Sheet 20 B132 performance is one above fitness minus fatigue. | Exact isolated identity error retained. |
| S6 | Positive-minimum published beta approximately equals daily sum plus nominal minimum. | Hypothesis compatible with a nonzero initial load counted in tables; not proof or a correction to stored zero. |
| S7 | Sheet 19 terminal 524.0833 versus Table S2 527; several efficiency discrepancies exceed display rounding. | All values/rounding comparisons exported; unresolved. |
| S8 | One-sample shifted linear OCT hypothesis greatly improves fit but leaves residuals up to about 0.088 a.u. in state comparisons. | Diagnostic only; no exact source-numerics claim or broadened pass tolerance. |

Evidence: `docs/DATA_INVENTORY.md`, `docs/NUMERICAL_VALIDATION.md`, `results/tables/member_1/` and immutable source files.



## Member 3 decision update — 2 December 2026

This update supersedes earlier statements about Member 3's
technical implementation and authorization status.

| ID | Status and decision | Rationale / evidence |
| --- | --- | --- |
| C19 | Member 3 exploratory technical implementation authorized by the user. | Explicit implementation request, including incremental commits on `member-3-improvement`. Academic approval remains separate. |
| C20 | Shared evaluation metrics implemented. | Exact load integrals, terminal states, peak fatigue, efficiency, objective value and independent constraint violations in `src/evaluation.py`. |
| C21 | Constrained SLSQP implemented for exploratory investigation. | Exact affine state matrices, analytical objective gradients, fatigue ceilings, prescribed recovery days and daily load-change limits. |
| C22 | Numerical feasibility tolerances provisionally selected. | 1e-6 percentage points for load constraints and 1e-6 arbitrary units for fatigue. Raw violations remain available. SLSQP ftol is 1e-11 for the scaled problem. |
| C23 | Original-problem solver equivalence verified. | All 24 validation trials passed. Maximum SLSQP control error against the analytical reference was approximately 6.22e-13 percentage points. |
| C24 | Exploratory comparative experiment design established. | Forty scenarios covering both athletes, matched baselines, individual constraints, combined restrictions and penalty sensitivity. |

### Outstanding decisions

- Instructor approval, healthcare relevance and individual/team
  submission arrangements remain unconfirmed.
- Team confirmation of final constraint thresholds and the
  comparative research design remains pending.
- No experimental fatigue threshold is a clinically validated limit.
- Exact publisher-source reproduction remains unresolved.
- Final comparative experiments, report integration and project
  acceptance remain pending.



## Member 3 technical completion — 2 December 2026

This section updates C19-C24 and supersedes earlier statements that Member 3's implementation and comparative results are unavailable.

| ID | Recorded decision or evidence | Status |
| --- | --- | --- |
| C25 | All 40 exploratory comparative experiments were executed and accepted. | Verified |
| C26 | All 36 matched comparisons were available; all 22 nested-objective checks passed. | Verified |
| C27 | All active constraints satisfied their declared numerical feasibility tolerances. | Verified |
| C28 | Nine research figures were generated in PNG and SVG formats using recorded experiment data. | Verified generation |
| C29 | The Member 3 individual report was completed and committed. | Complete |
| C30 | Full integrated regression suite recorded 246 passes and one strict expected source-reproduction failure. | Verified |

### Updated interpretation of pending decisions

- P2: Member 3 exploratory technical implementation is explicitly authorized and complete.
- P6: Numerical evaluation tolerances are implemented for the exploratory experiment design. Exact zero-load efficiency handling is implemented; no near-zero threshold was selected.
- P7: The improved solver and evaluation contracts are implemented. Integration-lead acceptance remains pending.
- P8: The exploratory improvement consists of fatigue ceilings, prescribed recovery days and daily load-change restrictions, implemented with SLSQP. Final team acceptance remains pending.
- P9: Matched comparative experiments are complete under the recorded exploratory configuration. Final team acceptance of the research design remains pending.
- P10: The integrated environment successfully executed all recorded Member 3 experiments without dependency changes.

### Recorded implementation evidence

- `ab63a47`: original-problem solver validation results.
- `512f5cb`: comparative scenario catalog.
- `c451cad`: complete comparative experimental evidence.
- `9997d61`: comparative visualization artifacts.
- `1b4aab3`: completed Member 3 individual report.

### Remaining decisions

Instructor reference approval, healthcare-topic eligibility, the individual/team assessment arrangement, team acceptance of the exploratory restrictions, final report consolidation and integration review remain outstanding.

Publisher-source numerical discrepancies remain documented and unresolved.

No clinical validation or medically established fatigue limits are claimed.

## Final delivery decision — 4 December 2026

Owner: project owner / integration lead. Status: explicitly authorized.
Evidence: final-delivery brief and owner-supplied instructor approval table.
Team 4, the 2025 Yang–Lin reference and OCT/Python–SciPy methodology are approved.
Do not infer clinical effectiveness or retroactively invent the approval date.
The current brief authorizes concise final paper, original-theme offline HTML,
faithful PDF/PPTX and new submission/review archives. Validated scientific modules,
source bytes, numerical evidence and `submission/Final_Submission.zip` remain protected.
Publisher article is CC BY 4.0; supplementary-file reuse is unclear, so new ZIPs
omit them and supply verified official-download steps. No new experiments,
training, Git mutation or external submission is authorized for this delivery.
