# Member 1: mathematical model and data contribution

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

Member 1 is the integration lead and owns model, data preparation and source interpretation. The current user explicitly authorized Member 1 exploratory implementation on 29 November 2026, despite unresolved academic approvals. This guide supersedes its setup-only version. Other members' responsibilities are unchanged.

## Completed technical artifacts

| Responsibility | Evidence |
| --- | --- |
| Source mathematics, both athlete sets, units, objectives and control dependencies | `docs/MODEL_MATHEMATICS.md` |
| All-sheet audit and provenance-preserving reader | `src/data_loader.py`, `docs/DATA_INVENTORY.md`, processed catalog/CSV |
| Shared continuous simulator | `src/model.py`; API v1 in `docs/INTEGRATION.md` |
| Independent model checks and source diagnostics | Member 1 tests, `docs/NUMERICAL_VALIDATION.md`, results tables |
| Fixed-schedule simulations and figures | `scripts/member_1_analysis.py`; 29 figures under Member 1 results |
| Report contribution and team handoff | `report/member_1.md`, `docs/MEMBER_1_HANDOFF.md` |

Use the same required source reading as before: `AGENTS.md`, project overview, integration, decisions/progress, source records, university statement, original paper and relevant supplementary sections/native equations. Read current numerical evidence before changing the shared model or interpreting workbook comparisons.

## Acceptance status and ownership

The continuous equations, parameter sets, data mapping and pure simulator are implemented and independently verified. Full source reproduction remains incomplete because the traditional trajectories have inconsistent state-implied forcing and the exact OCT numerical convention is unknown. Under the finalization request, Member 1 is technically complete and ready for handoff. Exact reproduction is not mandatory; academic approval and physiological validation are not claimed. The report accurately records the executed contribution and its limits.

Keep future changes simple and in owned files. Coordinate changes to the shared contract with affected Members 2/3; preserve source bytes, stable IDs, units and time/control semantics. Do not implement their optimizers or select improvements. Do not stage, commit, push, merge or switch branches without explicit authorization.

## Reproduction

```powershell
.venv\Scripts\python -m scripts.member_1_analysis
.venv\Scripts\python -m pytest
```

Use the tested environment lock when recreating the local environment. See handoff for a runnable API example and future member prompts. Tests have 62 ordinary passes and one strict expected failure exposing unresolved continuous-source reproduction.

## Remaining Member 1 work

No mandatory Member 1 technical work remains. Record academic confirmations when obtained and coordinate future contract changes. Revisit source inconsistencies only if new evidence or a genuine implementation defect warrants it. Preserve existing transparent error metrics while investigating. No unresolved assumption should be promoted to a confirmed source method without evidence.


Portable test evidence and publication checks: `.venv\Scripts\python -m scripts.member_1_checks`. Raw local logs remain under ignored `tmp/member_1_review/`; published evidence uses relative paths. To run only correctness/data checks, use `.venv\Scripts\python -m pytest -m "not source_reproduction"`. The full suite retains the strict expected reproduction failure.
