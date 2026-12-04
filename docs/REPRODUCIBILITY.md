# Reproduce the final core project

Run commands from the project root on Windows. The research lock is
`requirements-member1-lock.txt`. Historical Member 3 experiments used Python
3.13.3; final integration is checked with Python 3.12.10 and the same lock.
No editable document software is required to run the research.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-member1-lock.txt
New-Item -ItemType Directory -Path .\tmp -Force
python -m scripts.prepare_sources --download-missing-archive
python -B -m pytest -p no:cacheprovider
python -m scripts.member_1_analysis
python -m scripts.member_2_analysis
python -m scripts.member_3_validation
python -m scripts.member_3_scenarios
python -m scripts.member_3_analysis
python -m scripts.member_3_figures
python -m scripts.prepare_sources
```

Existing environments can be reused. Both `src/` and `scripts/` must remain
under the same root. Scripts use this root for input/output paths. Run in a
separate extracted copy to preserve submitted numerical evidence: these commands
regenerate `data/processed/` and `results/`. Timings, timestamps, manifests and
last floating-point digits can vary by platform; compare research values using
declared numerical tolerances rather than comparing complete files bytewise.

All five original files listed in `references/SOURCES.md` are required for the
complete source audit. Four are tracked; `references/supplementary_92086.zip`
is deliberately ignored by Git. The bootstrap retrieves only that missing ZIP,
checks its exact SHA-256 and size before writing, and verifies both extracted
members against it. Existing files are never replaced. The final local source
package includes the unchanged ZIP, so its research workflow is offline after
dependency installation. A clean clone needs internet access for that download.
If the publisher blocks access, obtain the original supplementary download
manually using the URL in `references/SOURCES.md`, retain its filename and run
`python -m scripts.prepare_sources`. An HTML error page or modified archive is
not accepted. Never change expected hashes to bypass a failure.

The workbook is publisher simulation output, not measured athlete data. The
strict expected source-reproduction failure must remain visible. Successful
tests establish mathematical/numerical verification, not exact publisher
reproduction or physiological validity.

## Optional editable-document exports

Research requirements remain separate from `requirements-documents.txt`.
Install that file in a document environment alongside the research lock.
PowerPoint export uses `python -m scripts.export_presentation`. The existing
Word/PDF exporter uses Pandoc and desktop Microsoft Word on Windows:

The final export checks used python-pptx 1.0.2 (Python 3.12.14), Pandoc 3.6.1
from pypandoc-binary 1.15, and native Office 16. The pinned document requirements
record the presentation library and its additional dependencies; Pillow is
already pinned by the research lock. These versions are separate from the
Python 3.12.10 environment used for final research calculations.

```powershell
python -m pip install -r requirements-documents.txt
$env:PATH = (python -c "import pathlib,pypandoc; print(pathlib.Path(pypandoc.get_pandoc_path()).parent)") + ';' + $env:PATH
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/export_final_paper.ps1
python -m scripts.export_presentation
```

Office COM requires a working interactive Windows Office installation. PDF
inspection and archive/XML checks do not replace native Word/PowerPoint opening.
The manuscript exporter formats and saves DOCX first, then invokes
`scripts/export_word_pdf.ps1` in a fresh PowerShell/Word process for PDF output;
both scripts must remain together. This avoids the same-process PDF automation
stall observed during final integration. A fresh PDF is staged locally before
the previous completed PDF is replaced.
Final export verification and any remaining limitations are recorded in
`docs/FINAL_VALIDATION.md`. Authoring tools are not clinical validation tools.

## Package and rights

`python -m scripts.build_submission_package` creates the local submission ZIP.
The source archive contains code, tests, instructions, original inputs, processed
data and recorded results. The university's mandatory items are the individual
mini research paper, Python code and main reference; editable Word, slides and
supporting evidence are additional materials. Joint submission permission is
still unconfirmed. Original source attribution and rights are retained in
`references/SOURCES.md`; the local package does not grant public redistribution
rights to supplementary files or the university statement. Confirm applicable
permissions before external redistribution. Nothing is uploaded by the builder.
