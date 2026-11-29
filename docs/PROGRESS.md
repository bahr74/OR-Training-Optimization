# Progress and handoff record

Updated 29 November 2026. Member 1 exploratory technical implementation is authorized by the current user request. Academic approval and final submission eligibility remain unconfirmed. This file distinguishes mathematical verification from source reproduction and from other members' unimplemented work.

| Milestone | Status | Completed evidence / checks | Remaining dependency |
| --- | --- | --- | --- |
| Setup/source collection | Retained complete | Existing root and source originals reused; provenance and fingerprints retained. Prior verified empty-directory cleanup is unchanged. | No additional setup/Git work required. |
| Academic prerequisites | Unconfirmed | Statement reread locally; deadline remains 28 December 2026. No approval invented. | Instructor approval, healthcare fit, individual/team arrangement. |
| Member 1 technical completion | Complete; ready for handoff | Final review, 62 passing correctness/data tests, preserved reproduction diagnostic, portable evidence and consistent API/configuration. | Academic approval and future member decisions remain separate. |
| Member 1 authorization | Confirmed for exploratory technical scope | Current explicit instruction authorizes modeling/data/simulation/tests/docs and local dependencies. | Does not authorize Member 2/3 optimizer implementations or Git mutations. |
| Member 1 equations | Complete for continuous model | Main PDF equations inspected; supplement native fractions/exponents/min-max checked; source references and independent state derivations documented in `docs/MODEL_MATHEMATICS.md`. | Publisher proof wording caveat documented; solver convergence remains Member 2. |
| Member 1 full data analysis | Complete audit | 21 sheets, 2,709 rows, headers/scenarios/parameters, missing fields, all endpoints, time grids, duplicates, bounds and identity examined. Processed source data and provenance catalog generated. | Source anomalies remain unchanged. |
| Member 1 shared simulator | Implemented and mathematically verified | Pure `simulate(...)`, exact constant/linear forcing, both athlete sets, initial conditions and input/unit validation. Analytical and independent ODE checks passed. | Affected members review v1 before dependent solver work. |
| Member 1 fixed-schedule experiments | Executed | 12 diagnostic conventions, 504 variable/error records, eight verification schedules and grid refinement. 29 figures; run manifest records settings/versions/source hashes. | No independent optimization performed. |
| Member 1 source reproduction | Partial; critical discrepancies unresolved | Extra no-OCT states agree with daily impulses to roundoff; shifted OCT interpolation improves fit. Traditional final-state inconsistencies, identity error and table mismatches investigated. | Exact reproduction remains limited; the user explicitly accepted quantified limitations as compatible with technical completion. |
| Member 1 report / handoff | Finalized for technical handoff | `report/member_1.md`, `docs/MEMBER_1_HANDOFF.md`, API docs, decision updates and runnable examples; ready-to-copy prompts for Members 2/3. | Academic/source-reproduction limitations and final review retained. |
| Member 2 original baseline/FBSM | Not implemented | `src/baseline.py` and responsibilities unchanged. Mathematical dependencies and discrete-consistency cautions handed off. | Separate authorization, shared API review, FBSM settings and source validation. |
| Member 3 improvement/evaluation | Not implemented | `src/improvement.py`, `src/evaluation.py` and responsibilities unchanged. No solver/constraint selected. | Separate authorization, team improvement confirmation, baseline and fair comparison plan. |
| Individual academic contributions | Member 1 draft/evidence only | Member 1 report records actual contributions. No claim that repository roles satisfy assessment or that other member reports exist. | Instructor arrangement and each member's own work. |
| Git publication | Not performed | Active `member-1-model` branch verified; no staging, commit, push, merge or branch switch. | Explicit authorization for any Git mutation. |

## Finalization acceptance

Member 1 is technically complete and ready for team handoff under the user's finalization acceptance criteria: correct mathematics, verified simulation/data pipeline, quantified source discrepancies and consistent future numerical conventions. Exact workbook reproduction is not an acceptance requirement. Academic approval and final submission readiness remain separate and unconfirmed.

The final review found no equation, parameter, state propagation, initial-condition or performance calculation defect. The export-directory check was defensively hardened to compare case-insensitively, with checks for `RAW` and `REFERENCES`. Follow-up verification confirmed Windows already canonicalizes the existing source-directory aliases; this is not classified as a reproduced data-processing defect. Portable evidence generation now preserves raw local test logs in ignored scratch space while exporting logs without workstation paths. The source reproduction test was moved intact to `tests/test_member_1_reproduction.py`, marked `source_reproduction`; its 1e-8 tolerance and strict expected-failure behavior remain unchanged. Mathematical correctness tests are separate.

The primary team configuration is fixed in integration/handoff. Main-report figures are limited to constant-load verification and one published-schedule comparison; detailed plots/tables remain supplemental evidence. `scripts/member_1_checks.py` regenerates test evidence and source/Git/path/link publication checks without staging or publishing anything.

## Actual validation record

- Analysis command: `.venv\Scripts\python -m scripts.member_1_analysis`, executed successfully. All recorded original hashes match before and after.
- Final automated suite: **62 passed, 1 strict expected failure, zero ordinary failures/errors, zero ordinary skips**. `results/tables/member_1/pytest_summary.txt` and JUnit XML retain evidence. The xfail is an unresolved continuous/source comparison, not a mathematical check made to pass by increasing tolerance.
- First test attempt: 61 passes, 1 expected failure and 1 setup error caused by denied access to the default Windows pytest temporary directory. Added `pytest.ini` using the repository-local `tmp/pytest_member_1`; the rerun passed all ordinary checks. No scientific tolerance was weakened.
- Zero/constant-load experiment errors <=9.1e-13 a.u. with independent closed forms. Independent DOP853, nonuniform controls, invalid inputs, performance identity, tiny intervals and grid-consistency tests passed.
- Source/data checks: exact sheet IDs and counts, preserved below-bound/day-zero values, missing-state policy, independent discrete convolution and CSV round trips verified. Source-table discrepancies and the isolated Sheet 20 error are exposed, not corrected.
- The local `.venv` contains only needed research/test/source-inspection packages. `requirements-member1-lock.txt` and the run manifest record actual versions. Jupyter was not required. Global Python was not modified.
- Visual QA: all 29 figures reviewed in contact sheets, with representative full-size checks of source comparisons, missing-reference cases and independent verification. No PDF/DOCX/workbook originals were resaved.

No physiological, clinical or real-athlete validation was performed. No FBSM/improved solver convergence result exists. Pending decisions are in `docs/DECISIONS.md`.
