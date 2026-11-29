# Decision record

Updated: 29 November 2026. All local file paths are relative to the repository root. This file records evidence and decisions, not implementation permission. Member 1 coordinates shared changes; each member updates relevant entries after authorized decisions, with date, rationale, source and affected contracts. Keep pending choices pending until the appropriate approval is recorded.

## Confirmed facts and setup decisions

| ID / area | Confirmed fact or decision | Rationale and source | Owner |
| --- | --- | --- | --- |
| C1 / methodology | Optimal Control Theory (OCT) is the original methodology; FBSM is the original numerical algorithm. | Preserve source method identity: `references/Yang_Lin_2025.pdf`, Section 2.2. | Members 1-2 |
| C2 / mathematics | The source model uses fitness/fatigue decay dynamics, performance offset plus fitness minus fatigue, terminal fitness minus fatigue and a squared-load penalty, with bounded load. | Paper Eqs. (4)-(12); `references/Supplementary material.docx`, Section 2, Eqs. (S5)-(S25). This is a source description; final implementation transcription and checks remain pending. | Member 1 |
| C3 / source settings | Main source cases use 128 days, zero initial states, `(tau1,tau2,k1,k2)=(25,10,1,2)`, `A=0.0003`, upper load 100 and lower loads 0/20/40. Supplementary cases also use `(30,5,1,2)`. | Paper Section 2.3 and supplementary Section 3. These are published simulation settings, not measured athlete parameters or hidden code defaults. | Members 1-2 |
| C4 / data | The 21-sheet workbook contains simulation outputs, not real-athlete measurements. Original files are immutable. | `data/raw/Supplementary data.xlsx` titles/headers; paper simulation sections; `docs/DATA_INVENTORY.md`. | Member 1 |
| C5 / metrics | Include terminal performance, cumulative unsquared load and their ratio, training efficiency. Zero cumulative load gives undefined efficiency (`None`, null/blank with explicit status), never zero/infinity. | Paper Table 1 and supplementary Tables S1-S2 define the ratio; zero-denominator handling is a project reporting convention approved in the cleanup request. Numerical thresholds/quadrature remain pending. | Member 3, coordinating with Member 2 |
| C6 / architecture | Keep four research modules, simple functions/arrays/dicts and the seven requested dependencies. Member 1 owns model/data, Member 2 baseline, Member 3 improvement/evaluation; Member 1 leads integration. | User brief and cleanup request; `AGENTS.md`. No new modules/frameworks needed. Detailed signatures remain provisional. | Member 1 |
| C7 / archive and cleanup | Keep the supplementary ZIP locally but ignore its exact Git path. Track the extracted originals and provenance. Remove only the verified empty nested directories, non-recursively. | Explicit user cleanup approval; repeated filesystem/Git checks found only an empty `.git/`, no repository/history or unique files. Archive member bytes match extracted originals; URL/hash retained in `references/SOURCES.md`. Completed 29 November 2026. | Member 1 / setup |
| C8 / scope | Cleanup/documentation are authorized. Algorithms, installation, staging, branches, commits and pushes are not authorized. | Current user instructions. Implementation requires a separate authorization and prerequisites below. | All members |
| C9 / university requirements | Individual healthcare mini paper, approved 2025/2026 reference, Python, baseline, meaningful contribution/comparison, report/code/reference and regular progress. Deadline: 28 December 2026, week 11. | `references/OR Final Project.pdf`, pages 1-2. Topic/team eligibility and actual approval remain unconfirmed. | Member 1 |

## Pending decisions and prerequisites

| ID / area | Pending item | Rationale / evidence needed | Owner and dependency |
| --- | --- | --- | --- |
| P1 / eligibility | Instructor approval, sports-training healthcare fit and team-to-individual submission arrangement. | University statement requires individual healthcare work and reference approval before implementation. Record actual confirmation, not an assumption. | Member 1; blocks implementation |
| P2 / authorization | User authorization to begin implementation. | Cleanup permission does not authorize coding algorithms. | All members; blocks implementation |
| P3 / mathematics | Verify equation transcription, signs, units, initial-state/performance-offset semantics, positive `A` assumptions and analytical control Eq. (S25). | Read original equation layouts. A source's proof/claim is not an independently validated project result. Keep initial zero-state reproduction simple; generalized states are not yet required. | Member 1 with Member 2; before coding |
| P4 / numerics | Time/load indexing, nodal versus interval convention, interpolation, integration method/internal steps/tolerances and cumulative-load quadrature/day sum. | Workbook daily samples do not establish the original internal numerical scheme. Review source discrepancies below. | Members 1-3; before contract acceptance |
| P5 / algorithm | FBSM stopping norm, maximum iterations, update/projection and any relaxation. | Paper Section 2.2 reports an absolute iterate-change criterion below `1e-6`; operational norm and undocumented details require an explicit choice. Do not silently invent source settings. | Member 2; depends on model contract |
| P6 / validation | Reference tolerances, feasibility tolerance and near-zero efficiency threshold. | Justify from source precision, scaling and convergence investigation. Do not choose tolerances merely to make comparisons pass. | Members 1-3 |
| P7 / architecture | Accept provisional signatures, numerical settings fields, trajectory/result/summary schemas, comparison plan and data-reader location. | `docs/INTEGRATION.md` proposes a simple shared simulator and explicit evaluation stage; no API is implemented yet. | Member 1 with Members 2-3 |
| P8 / improvement | Choose meaningful modification, constraint definitions/units/limits and solver. SLSQP, fatigue ceilings, recovery rules and load budgets remain proposals. | Team confirmation required by user brief. Changing a solver alone may not constitute meaningful research improvement. No threshold is clinically validated by default. | Member 3 and team; before improvement implementation |
| P9 / comparison | Approve common scenarios/metrics and intentional objective/constraint differences. | Keep shared model/numerics fixed; compare tradeoffs with common metrics and label native objectives. See `docs/INTEGRATION.md`. | Members 2-3 with Member 1 |
| P10 / environment | Install only after authorization, then record tested dependency versions. | Requirements are prepared, not installed or compatibility-tested. | Member 1; before research execution |

## Source discrepancies retained unchanged

| ID | Evidence | Current disposition / owner |
| --- | --- | --- |
| S1 | Paper Section 2.3 describes tapering to 30; workbook Sheets 1 E132 and 12 C132 end at 25. | Unresolved. Keep both descriptions; Member 2 investigates with Member 1 before claiming reproduction. |
| S2 | Day-zero load is zero in source sheets even for positive-lower-bound OCT cases. | Unresolved control/indexing interpretation; Member 1 coordinates. Do not overwrite or automatically enforce that value in the mathematical control. |
| S3 | Sheet 3 E5 is about 19.9998474 and Sheet 4 E5 about 39.9996948 under nominal bounds 20 and 40. | Source numerical deviations preserved. Member 2 investigates; tolerances pending. |
| S4 | No-OCT Sheet 1 day-one fitness/fatigue are 100/200. | Check daily-update versus continuous-equation interpretation; Members 1-2. No discretization conclusion inferred yet. |

Detailed sheet/cell evidence is in `docs/DATA_INVENTORY.md`; source checksums are in `references/SOURCES.md`. Do not correct originals to resolve a disagreement. Record any later reproduction interpretation and its consequences here, then update the integration contract and progress record.
