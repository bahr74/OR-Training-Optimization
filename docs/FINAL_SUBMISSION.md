
# Final Project Submission Record

## Project

Optimal Training Load and Fatigue Management:
A Constrained Optimal Control Approach Using SLSQP

Course: Operations Research in Healthcare

Submission deadline: 28 December 2026.

## Technical implementation status

The planned technical implementation is complete.

All three members' contributions are integrated into the main
technical implementation through merge commit f462101.

The final integrated regression suite reports:

- 246 passed tests.
- One strict expected source-reproduction failure.
- Zero unexpected test failures.

Member 3 experimental evidence includes:

- 24 successful repeated solver-validation trials.
- 40 accepted comparative scenarios.
- 36 available matched comparisons.
- 22 successful nested-objective checks.
- Nine research figures in PNG and SVG formats.

The final numerical source files and original dependency
requirements remain unchanged during academic finalization.

## Academic deliverables

| Deliverable | Repository location |
| --- | --- |
| Consolidated manuscript | report/final_paper.md |
| Editable Word manuscript | report/exports/Mini_Research_Paper.docx |
| Formatted PDF manuscript | report/exports/Mini_Research_Paper.pdf |
| PowerPoint presentation | report/exports/Project_Presentation.pptx |
| Oral-defense guide | report/defense_notes.md |
| Python implementation | src/ |
| Experimental workflows | scripts/ |
| Regression tests | tests/ |
| Original reference paper | references/Yang_Lin_2025.pdf |
| Original supplementary workbook | data/raw/Supplementary data.xlsx |
| Numerical evidence | results/ |

## Document verification

The formatted Word manuscript contains:

- 16 tables.
- 51 editable mathematics objects.
- Five embedded research figures.

The PDF manuscript contains 20 pages and includes the
conclusion and references.

The PowerPoint presentation contains:

- 15 slides.
- 15 slides with speaker notes.
- Six editable tables.

PowerPoint archive-integrity verification passed.

Structural document verification is not a replacement for
final visual and academic review.

## Individual contribution records

The individual research contributions remain available at:

- report/member_1.md
- report/member_2.md
- report/member_3.md

The consolidated manuscript preserves the individual
contribution statements.

## Research reproduction

The primary computational environment is recorded in:

requirements-member1-lock.txt

Use the documented Python installation procedure in README.md.

Run the analysis scripts and regression tests from the
repository root.

Create the repository-local tmp directory before running
pytest on Windows.

## Document reproduction

Word and PDF export:

- Pandoc.
- Desktop Microsoft Word on Windows.
- scripts/export_final_paper.ps1.

PowerPoint export:

- Python with python-pptx version 1.0.2.
- scripts/export_presentation.py.

Document-generation dependencies are maintained separately
from the research-computation environment.

## Supplementary archive requirement

The original publisher supplementary archive is required
for the complete Member 1 source-integrity verification.

Its expected location is:

references/supplementary_92086.zip

Its expected SHA-256 fingerprint is:

9a22b6e200b0157ecac645f6067a55566fe0ca0c808b117217b9c77c46d83b55

The archive is deliberately excluded from Git because its
extracted original workbook and supplementary document are
already preserved.

For complete reproducibility, supply the unchanged archive
alongside the tracked source files, subject to applicable
redistribution permissions.

Alternatively, retrieve the original archive from the
publisher using the provenance information recorded in
references/SOURCES.md, and verify its fingerprint.

## Final packaging

The submission package should include:

- Mini_Research_Paper.pdf
- Mini_Research_Paper.docx
- Project_Presentation.pptx
- Python_Source_Code.zip
- Yang_Lin_2025.pdf

The Word document and PowerPoint presentation are supporting
deliverables rather than explicitly mandatory components
of the original university statement.

The source-code archive should include the research
implementation, tests, experimental scripts, original input
data, recorded results, dependency files and documentation.

Exclude virtual environments, temporary files, Python
caches and Git repository metadata.

## Academic status and limitations

The research uses illustrative athlete parameter sets and
simulated trajectories.

The additional fatigue and recovery restrictions are
exploratory mathematical assumptions, not clinically
validated thresholds.

Exact reproduction of all publisher workbook trajectories
is not claimed.

The consolidated manuscript is a shared research document.

The university statement specifies individual mini research
papers and requires approval of the selected reference
before implementation.

Instructor approval, acceptance of the healthcare relevance,
and permission for a joint submission must be confirmed.

Technical completion does not establish academic approval.

## Reference

Yang, Y., and Lin, C.-Y. (2025).

Feasibility of Using Optimal Control Theory and
Training-Performance Model to Design Optimal Training
Programs for Athletes.

https://doi.org/10.32604/cmes.2025.064459
