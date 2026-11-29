# Decision record

Updated 29 November 2026 by Member 1 / integration lead. Source facts, technical choices and academic approvals are distinct. This revision supersedes setup-era implementation gates only for the explicitly authorized Member 1 exploratory work. All paths in code spans are relative to the repository root.

## Confirmed facts and current decisions

| ID | Status and decision | Rationale / evidence | Owner and affected callers |
| --- | --- | --- | --- |
| C1 | Confirmed: OCT is the original methodology; FBSM is its numerical optimization algorithm. | Paper Section 2.2. | Members 1-2 |
| C2 | Verified equations and signs; model/analytical-control dependency map complete. | `docs/MODEL_MATHEMATICS.md`; PDF equation layout and native OMML inspected. | Member 1; Members 2-3 consume shared model |
| C3 | Both published parameter sets, main A, bounds, horizon and zero conditions verified. | Paper Section 2.3; supplementary Sections 3-4. No physiological calibration claimed. | Member 1 |
| C4 | Confirmed: all 21 source sheets contain simulated outputs; originals immutable. | Full audit, source descriptions and before/after hashes in run manifest. | Member 1 |
| C5 | Retained: efficiency is terminal performance / unsquared cumulative load; zero denominator gives None and explicit undefined status. | Paper Table 1, supplementary Tables S1-S2; prior setup decision. Numerical metric implementation remains Member 3. | Member 3 with Member 2 |
| C6 | Architecture retained; small `src/data_loader.py` and `scripts/member_1_analysis.py` added. | User explicitly allowed a separate reader and requested reproducible execution; keeps equations independent of I/O/plotting. No frameworks. | Member 1; data callers Members 2-3 |
| C7 | Retained source archive/cleanup policy. | Original ZIP retained and ignored by exact path; prior setup removed only verified empty nested directories. Existing root reused. | Integration lead |
| C8 | Member 1 implementation, local venv/necessary dependencies, tests, fixed-schedule experiments and shared documentation authorized. Git mutations and other members' optimization implementations remain unauthorized. | Current explicit user request, 29 November 2026; active branch verified `member-1-model`. | Member 1 |
| C9 | University requires individual healthcare work, approved recent reference and individual meaningful contribution; deadline 28 December 2026. | `references/OR Final Project.pdf`, pp. 1-2, read locally. No academic approval inferred. | Integration lead |
| C10 | Selected: exact propagation of continuous model with explicit left/right/linear nodal control. Recommended future optimizer convention exact/left; source primary comparison exact/right. | Independent analytical and DOP853 checks; twelve-method source investigation. No single convention reproduces all source states. | Member 1 technical v1; Members 2-3 must use matching settings in comparisons |
| C11 | Implemented API v1: existing simulate signature, explicit units/settings, five trajectory arrays plus metadata. Generalized performance offset is an intercept. | User authorized API finalization; mathematical semantics in `docs/INTEGRATION.md`. No dependent solver implementation currently exists. | Integration lead; all future callers |
| C12 | Source processing normalizes names only; 17-digit CSV, missing states preserved, stable sheet-specific IDs and row/cell provenance. | Full 21-sheet analysis and round-trip tests. | Member 1 |
| C13 | Mathematical atol 1e-9 a.u.; discrete source/identity audit atol 1e-8 a.u.; no loose full-source reproduction tolerance. | Scale/roundoff rationale in `docs/NUMERICAL_VALIDATION.md`; actual errors far below mathematical tolerance. One strict source-comparison xfail retained. | Member 1; future solvers need separate tolerances |
| C14 | Load integrals must match forcing: exact constant/linear interval formulas; simulator settings exclude evaluation/optimizer tolerances. | Separation of pure state model from evaluation. Exact squared integral differs from trapezoid of squared nodes for linear controls. | Member 1 specification; Member 3 to implement/coordinate |
| C15 | Installed environment is local `.venv`; necessary subset only, no Jupyter. | Actual versions in lock and manifest; package imports and tests executed. PyMuPDF 1.26.6 used for source inspection only. | Member 1 |
| C16 | Final primary team configuration: daily 0..128 grid, 129 nodes/128 left-held interval loads, zero original initial state, exact propagation; copy the final bookkeeping load. | Finalization review; explicit configuration and rationale in integration/handoff. Same convention required for both optimizers unless an experimental change is explicitly approved. | Member 1 / lead |
| C17 | Member 1 technical completion accepted independently of exact published-result reproduction. | Current user finalization criteria; independent tests and data/contract review. Expected reproduction failure remains separate and unchanged in tolerance. | Member 1 / lead |

## Pending decisions and research limitations

| ID | Status | Evidence or decision still needed | Owner / effect |
| --- | --- | --- | --- |
| P1 | Academic eligibility/approval unresolved. | Instructor reference approval, sports-training healthcare fit and individual/team submission arrangement. User authorized Member 1 exploration despite this gap. | Lead; blocks claims of approved academic submission |
| P2 | Member 1 authorization resolved by C8; Member 2/3 implementation not authorized by that request. | Separate explicit scope for subsequent optimizer work. | Members 2-3 |
| P3 | Equation transcription resolved; continuous mathematical implementation verified. | Supplement proof wording about terminal values being constants is insufficient across controls; independent affine-terminal/strict-concavity reasoning is documented. | Member 1; no solver convergence inferred |
| P4 | Publisher's exact internal numerical convention unresolved. | Source code/clarification or further evidence; residual OCT shift/interpolation mismatch and traditional inconsistency remain. | Members 1-2; full source reproduction incomplete |
| P5 | FBSM details pending. | Discrete adjoint consistent with shared exact propagation, stopping norm, max iterations, projection, relaxation and terminal-node bookkeeping. Paper iterate-change threshold alone is insufficient. | Member 2 |
| P6 | Optimizer feasibility, stopping and near-zero efficiency tolerances pending. | Choose based on method/scaling; do not adopt source bound residuals as automatic tolerances. Member 1 model tolerances resolved by C13. | Members 2-3 |
| P7 | Model/data API implemented; affected members' review still needed before solver integration. | No blanket approval of future optimizer/evaluation signatures; they remain proposals. | Lead and Members 2-3 |
| P8 | Improvement unselected. | Team confirmation of actual mathematical modification, units/limits, solver and contribution rationale. SLSQP, fatigue ceilings, recovery and load budgets remain candidates. | Member 3 and team |
| P9 | Final comparison plan pending. | Approved common settings and intentional objective/constraint differences; validated baseline. | Members 2-3 with lead |
| P10 | Runtime preparation resolved for Member 1. | Broader notebook/solver dependencies require later need-based verification. | Member 1 |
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
