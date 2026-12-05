# Final submission — Team 4, 4 December 2026

The owner-supplied approval table confirms Team 4, the Yang–Lin 2025 reference and
OCT/Python–SciPy methodology. It does not establish clinical efficacy, and the
approval's original date is not invented. Earlier dated pending statements in
historical records are superseded. The deadline is 28 December 2026 (week 11).

## Deliverables

| Item | Repository path | Final role |
| --- | --- | --- |
| Mini paper | `report/exports/Mini_Research_Paper.pdf` | Mandatory; 12 pages |
| Editable paper | `report/exports/Mini_Research_Paper.docx` | Native Word equations and editable tables |
| Paper source | `report/final_paper.md` | Scientific source for both exports |
| Primary presentation | `report/exports/Presentation.html` | Original stadium design, offline, 11 main + 2 backup slides |
| Presentation exports | `report/exports/Presentation.pdf`, `Presentation.pptx` in the same directory | 11 main PDF pages; faithful 13-slide image PPTX with notes |
| Delivery guide | `report/presentation_guide.md` | Ten-minute / 600-second plan |
| Approved reference | `references/Yang_Lin_2025.pdf` | Original supplied at archive root with CC BY attribution |
| New submission | `submission/Team_4_OR_Final_Submission.zip` | Complete university package; direct `Source_Code/` folder |
| Separate code upload | `submission/Python_Source_Code.zip` | Same portable source folder, independently uploadable |
| New review package | `review_package/OR_Final_Review_Package.zip` | Final artifacts, source, evidence and owner-provided templates |

Mandatory paper, source ZIP and reference are also copied individually to
`submission/`. The protected old `submission/Final_Submission.zip` is unchanged;
use the **new** Team 4 archive for this final delivery. No external upload is made.

## Requirement-by-requirement coverage

Read against `references/OR Final Project.pdf` (two pages), not prior AI reviews.

| Assignment requirement | Final evidence |
| --- | --- |
| Healthcare problem, question, objectives | Paper §1, §9; presentation slides 2–3; simulation-only scope explicit |
| Relevant approved 2025/2026 paper | Yang–Lin 2025, reference [1], supplied original; owner-confirmed approval record |
| Explain original OR model and assumptions | Paper §§2–3; exact dynamics, grid, objective and FBSM update |
| Mandatory Python implementation | `Source_Code/src/`, `scripts/`, `app.py`; NumPy/SciPy and tested dependencies |
| Reproduce baseline | Traditional and discrete-consistent FBSM; 8 converged cases; source discrepancies disclosed |
| Meaningful modification | Main SLSQP fatigue/recovery/ramp constraints; paper §3.2, slide 5 |
| Quantitative comparison | Paper §5/Table 3; 40 scenarios, 36 matches; archived CSVs and figures |
| OR and healthcare discussion | Paper §§9–10; no unsupported safety/injury/efficacy claim |
| Individual understanding/contribution | Table 6; individual reports and code-review guide; no invented bonus ownership |
| Mini paper + code + approved reference | Three individually identifiable root/loose deliverables |
| Regular follow-up | Historical progress/decisions retained; attendance or instructor assessment is not proved by software |
| Deadline | 28 December 2026, week 11; package prepared on 4 December |

## Selected evidence and scientific communication

Six paper figures cover both-athlete training/fatigue, Athlete 1 fitness/fatigue/
performance, both Pareto frontiers, an actual rolling missed-session case, AI
accuracy/timing and the actual dashboard. The deck additionally shows robust
worst-objective/feasibility comparisons and an actual saved prediction/repair/
optimized schedule in backup. No scientific image is fabricated.

The main contribution remains enforceable operational restrictions with costs:
peak fatigue falls 27.27%/23.56% while terminal performance falls 30.43%/31.05%.
Bonus evidence is concise: 50 feasible Pareto LPs; robust tested-scenario
feasibility; 22/24 completed rolling trials and two explicit stops; raw AI 0/27
feasible versus final repaired/SLSQP 27/27. Cold/warm local time is 0.1781/0.1551 s,
with 17/27 faster cases and offline preparation/generalization caveats.

Editorial work shortened the supplied 23-page design reference into a 12-page
mini paper, consolidated numerical tables and removed repeated derivations/file
inventories. Existing Times typography, cover identity, native math and tables
were retained. The source HTML's palette, fonts, header/footer and navigation
were retained; external font requests were replaced by embedded licensed assets.

## Quality assurance and preservation

`docs/validation/final_delivery.json` records final structural checks, archive
extraction checks, numerical consistency, core comparisons and file hashes.
`docs/validation/delivery_smoke_20261204.xml` records 56 newly passing lightweight
cases. Prior complete evidence remains **286 passed + 1 strict expected failure**
in `full_tests_20261204.xml`; these are separate checks. No experiments, labels
or models were regenerated during this delivery. The strict failure documents
continuous publisher-workbook disagreement; missing downloaded inputs are not
that expected numerical failure.

Every paper page and HTML/PDF slide was rendered for visual QA. DOCX has native
math and editable tables. All 13 PPTX slides open/render in native PowerPoint.
The HTML works offline at 1920×1080; arrows, notes, overview, appendix, theme and
fullscreen were checked. PPTX preserves appearance through full-slide images;
content is edited through the primary HTML. No claim of editable PPTX charts.

Production modules, original sources, primary/core numerical results and the
old core ZIP remain unchanged. New paper/export changes are expressly authorized
and are not misreported as identical to the old checkpoint. Saved bonus code,
data, models and numerical evidence are also unchanged; only separate final
communication plots were added. Full details are in the preservation manifest.

## Source rights and limitations

The article is CC BY 4.0. Separate supplement/data reuse is unclear, so new
packages omit the publisher ZIP/DOCX/XLSX and full normalized workbook CSV.
Official download/bootstrap steps and hashes are supplied; see `REDISTRIBUTION.md`.
The dashboard and saved results work without that download. Complete workbook
replay and all tests need it. Any separately requested supplementary upload needs
permission or an official link. Owner-provided course/template assets are for
private assessment/review, not assigned an invented public licence.

Scientific limits remain illustrative/simulated parameters, hypothetical fatigue
caps, unresolved exact source reproduction, finite robust scenarios, sampled
frontiers, causal but fallible recourse and limited ML generalization. Academic
approval does not remove these limits. No clinical validation is claimed.

## Git and handoff boundary

Work stays on `final-review-bonus`. No staging, commit, push, merge, branch switch
or external submission was performed. Review the working tree before any later
commit. Suggested commands after explicit approval only:

```powershell
git diff --stat
git status --short
# Stage an explicitly reviewed file list; do not blindly add protected artifacts.
git commit -m "Finalize Team 4 paper, offline deck and licensed submission packages"
git tag -a v1.1-final-delivery -m "Reviewed Team 4 core and bonus delivery"
```

A tag/commit would record the approved staged snapshot; no recommendation here
constitutes authorization to run those mutating commands now.
