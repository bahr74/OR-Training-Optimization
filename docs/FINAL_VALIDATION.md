# Final core integration verification

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

Date: 4 December 2026. Branch: `final-review-bonus`.
User authorization: final integration request following the independent audit.
No bonus features, staging, commits, pushes, merges or branch switches performed.

## Analytical correction

`scripts/member_2_analysis.py::_paper_continuous_control` now receives an
explicit `terminal_time`. Both callers pass the actual grid endpoint, 128 days
for the original experiments. Midpoint arrays no longer shorten the competition
horizon. Supplementary Eq. S25 is evaluated as

\[
w(t)=\mathrm{clip}\left(\frac{k_1e^{(t-T)/\tau_1}-k_2e^{(t-T)/\tau_2}}{2A},M_1,M_2\right).
\]

Nine new regression cases in `tests/test_member_2_continuous_reference.py`
check the scalar S22–S25 transcription for both athletes at T=64, 128 and
173.5 days, the first original midpoint, and grid refinement at T=160 days
with an independently integrated kernel. No production solver was changed.

Zero-lower-bound control RMSE, in percentage points:

| Athlete | Step, days | Previous reference | Corrected reference |
| --- | ---: | ---: | ---: |
| 1 | 1 | 2.999855699872 | 0.029279586819 |
| 1 | 0.125 | 0.413146646299 | 0.000632402662 |
| 2 | 1 | 6.835562002519 | 0.193880517330 |
| 2 | 0.125 | 0.802817821919 | 0.002198427731 |

Athlete 1's first daily midpoint value is now 10.151569874497%.
The daily maximum absolute control differences fall from 28.212917 to 0.330579
percentage points for Athlete 1 and from 77.087659 to 2.193436 for Athlete 2.
Corrected evidence: `results/tables/member_2/analytical_control_comparison.csv`
and `results/tables/member_2/grid_refinement.csv`. Member 2 evidence and plots were regenerated; plots
with no changed bytes are retained without unnecessary changes. The original
baseline-summary/published-table files are preserved because their numerical
meaning is unaffected. Regeneration changed only last-digit floating-point
values in those summary tables; their before-work bytes were retained deliberately.
Source-reproduction limitations are not resolved by this diagnostic correction.

## Complete workflow and tests

The isolated replay copied the project inputs, source, tests and recorded
results under ignored `tmp/final_integration/replay`. Commands all returned zero:

```powershell
python -B -m scripts.prepare_sources
python -B -m pytest -p no:cacheprovider -ra
python -B -m scripts.member_1_analysis
python -B -m scripts.member_2_analysis
python -B -m scripts.member_3_validation
python -B -m scripts.member_3_scenarios
python -B -m scripts.member_3_analysis
python -B -m scripts.member_3_figures
```

Result: 255 passed, one strict expected failure, no unexpected failures,
warnings or skips. The expected failure is
`tests/test_member_1_reproduction.py::test_unresolved_continuous_source_reproduction`;
its source-comparison tolerance was preserved. An initial scratch-copy attempt
omitted recorded results and produced three missing-input failures in figure
tests; copying the complete tracked evidence resolved those setup failures.
They were not suppressed or marked expected.

All 40 scenarios, 24 solver-validation trials, 36 matched comparisons and 22
nested-objective checks passed. Maximum recorded constraint violation in the
fresh run was 3.6039e-11, below its 1e-6 tolerance. Inactive constraints retain
their unavailable diagnostic fields and are not treated as failed checks.

## Independent numerical preservation checks

Before-work SHA-256 snapshots and original tables were retained under ignored
`tmp/final_integration/before*`. The following production modules match their
before-work bytes: `src/model.py`, `src/data_loader.py`, `src/baseline.py`,
`src/improvement.py`, `src/evaluation.py`. The stored primary-results table is
also byte-for-byte unchanged.

Fresh primary replay differences from the original evidence are at most
1.3279e-10 across research metrics (cumulative load); terminal-performance
difference is at most 4.1496e-11, objective difference at most 3.7289e-11.
All forty replay trajectories differ by at most 9.3678e-11 from the preserved
trajectories. Runtime and iteration counts are not scientific invariants.

An independent direct convolution of every held interval forcing, without
calling `simulate`, reproduces all forty state trajectories within 3.4107e-12.
Independently recomputed terminal states, peak fatigue, load, squared effort,
efficiency, objective and maximum consecutive-load change agree within
2.3284e-10. Machine-readable evidence, including unchanged module flags and
source hashes: `results/tables/final_integration/verification.json`.

The primary conclusion remains explicit scheduling constraints with measurable
trade-offs. Moderate constraints lower modeled peak fatigue by 27.27%/23.56%
and terminal performance by 30.43%/31.05% relative to original FBSM. This does
not establish solver superiority, clinical safety or physiological validation.

## Source bootstrap and archive checks

All five hashes in `references/SOURCES.md` match. ZIP CRC and both original
member bytes match the extracted sources. A temporary clean-input copy without
the ZIP successfully downloaded and verified the publisher archive. Deliberate
tampering of a temporary PDF copy was rejected; no repository source was changed.
Document dependencies are separate and the research lock is unchanged.
Installed research package versions were checked against every lock entry and
all matched. Package replay reused that verified environment; a new-machine
dependency installation was not independently tested.

## Documents and local package

Figure typography was enlarged without changing plotted research values. Native
PowerPoint 16 opened the regenerated 15-slide deck and exported all slides to
PNG. All slides retain speaker notes; six tables remain editable. Native-rendered
slide contact sheets and all nine research figures were visually inspected.
The exported DOCX retains 16 tables and 54 native mathematics objects. Export
tool versions: python-pptx 1.0.2 with Python 3.12.14, Pandoc 3.6.1 from
pypandoc-binary 1.15 and Microsoft Office 16. These document tools do not alter
the verified research environment or dependency lock.
The complete manuscript exporter returned zero after isolating PDF export in
`scripts/export_word_pdf.ps1`, a fresh PowerShell/Word process that opens the
saved DOCX read-only. Export in the original formatting process repeatedly
stalled on this machine; the isolated helper and the full revised exporter
both completed successfully. PDF staging preserves the previous complete PDF
until the new export succeeds. No manuscript design or equations were changed
by this export workaround.

The final PDF has 21 pages, all rendered and visually inspected; the corrected
analytical-reference section, mathematical expressions, main results and
enlarged figures were also inspected at page resolution. There are five
embedded figures. The usual DOCX renderer could not run because LibreOffice's
`soffice.exe` is absent; native Word PDF output supplied the layout verification.
Native compatibility was checked with installed Office 16, not every Office
version or operating system.

The local package's complete research workflow was replayed successfully after
extraction, using the verified research environment and no input downloads.
Outer checksums, inner/outer archive CRC and excluded-path checks passed.
The final source archive also includes both PowerShell export scripts; an
earlier draft package omitted the original `.ps1` because its suffix was not
on the allowlist. The allowlist was corrected and both script entries checked.
No virtual environment, Git directory, cache, temporary file or credential is
included. All package files are local; nothing was uploaded or submitted.

## Changed-file review

| Files | Purpose and verification |
| --- | --- |
| `scripts/member_2_analysis.py`, `tests/test_member_2_continuous_reference.py` | Explicit horizon; all callers reviewed; nine targeted cases and complete suite passed |
| `results/tables/member_2/analytical_control_comparison.csv`, `results/tables/member_2/grid_refinement.csv`, `results/tables/member_2/run_manifest.json` | Regenerated S25 diagnostics and provenance; discrete/production fields compared |
| `scripts/member_3_figures.py`, nine PNG/SVG pairs under `results/figures/member_3/`, `results/figures/member_3/figure_manifest.json` | Typography and shared legend; all figures visually checked, SVG XML parsed; numerical inputs unchanged |
| `scripts/export_final_paper.ps1`, `scripts/export_word_pdf.ps1`, `scripts/export_presentation.py` | Native exporter isolation, current test count and S25 speaker-note clarification; complete exports verified |
| Three files in `report/exports/` | Corrected text, editable mathematics/tables/notes and readable figures; native Word/PowerPoint checks |
| `scripts/prepare_sources.py`, `scripts/build_submission_package.py`, `requirements-documents.txt` | Verified bootstrap, explicit package allowlist and separate pinned document dependencies |
| `README.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md`, `docs/INTEGRATION.md`, `docs/PROJECT_OVERVIEW.md`, `docs/MEMBER_1_HANDOFF.md`, `docs/FINAL_SUBMISSION.md`, `docs/REPRODUCIBILITY.md`, this file | Current completion status, historical records, Windows setup, human decisions and final evidence reconciled |
| `report/final_paper.md`, all three member reports, `report/defense_notes.md` | Corrected metrics/test count, historical scope labels, source limitations and validation distinctions |
| `results/tables/final_integration/verification.json`, `submission/Final_Submission.zip` | Numerical preservation evidence, source hashes and organized local handoff |

Code/document whitespace checks and Markdown link checks passed. Matplotlib's
generated SVG files retain its normal path-line trailing whitespace; all nine
parse correctly. This is formatting in generated graphics, not a source or
numerical error. No original inputs or production solver modules changed.

Mathematical validation, exact publisher reproduction and physiological
validation are distinct. Academic/reference approval, healthcare eligibility,
team confirmation of thresholds and permission for joint submission remain
unconfirmed. Final technical readiness does not waive these requirements.
