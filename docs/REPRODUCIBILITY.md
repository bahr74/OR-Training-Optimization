# Reproducibility — final core and bonus delivery

Run from the repository root or extracted `Source_Code`. Python 3.12.10 and the
core lock were used for final numerical checks; historical Member 3 manifests
record Python 3.13.3. All original numerical manifests remain unchanged.

## Inspect without regenerating evidence

Follow the root README to install the core lock and constrained bonus requirements.
Launch `python -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false`.
Saved schema-v2 models and synthetic inputs are supplied. Paper and presentation
are already exported. The offline HTML requires only a modern browser.

Light verification (no corpus generation or fitting):

```powershell
python -m pytest tests/test_member_1_model.py tests/test_bonus_dashboard.py::test_dashboard_load_and_supported_slsqp_run tests/test_bonus_dashboard.py::test_dashboard_reports_unsupported_traditional_horizon -q
```

This delivery executed 56 passing cases. The preserved full suite has 286 passes
and one strict expected source-reproduction failure, recorded in
`docs/validation/full_tests_20261204.xml` and the bonus validation manifest.

## Source-workbook audit and optional regeneration

The new archives omit the original supplementary ZIP/DOCX/XLSX and complete
normalized workbook CSV because separate redistribution terms are unclear.
The article is supplied under CC BY 4.0. Course statement is retained for private
assessment; no public reuse licence is inferred. See `REDISTRIBUTION.md`.

Before the full suite or any workbook-based analysis:

```powershell
python -m scripts.fetch_research_inputs --download
python -m scripts.prepare_sources
python -m pytest -q
```

The helper copies the adjacent supplied article to its expected source path,
retrieves the official supplement, verifies hashes before writing and extracts
only original named members. Existing different files cause an error, never an
overwrite. Manual publisher download is also supported. Do not relax hashes or
xfail conditions. An internet connection is required for this bootstrap and
initial dependency installation, not ordinary dashboard/model inspection.

For optional core and bonus regeneration use the commands in the README, in a
separate extracted copy: experiment runners write `data/processed/` and `results/`.
The surrogate `--reuse-dataset` command intentionally refits/evaluates models;
it is not necessary for the delivered dashboard. No experiment or model training
was repeated for final communication production. Timings and final floating-point
digits can vary across platforms.

## Rebuild documents from saved data

Document tools are separate from research dependencies. The tested stack is
Pandoc 3.6.1, Word/PowerPoint 16, python-pptx 1.0.2, Python 3.12.14 for PPTX export,
and Playwright with an installed Chromium-family browser. `requirements-documents.txt`
records Python document packages. Node renderer version details are in final QA.

```powershell
python -m pip install -r requirements-documents.txt
python -m scripts.final_delivery_figures
python -m scripts.build_final_presentation
npm install --no-save playwright
node scripts/render_final_deck.cjs
python -m scripts.export_final_pptx
$env:PATH = (python -c "import pathlib,pypandoc; print(pathlib.Path(pypandoc.get_pandoc_path()).parent)") + ';' + $env:PATH
powershell -NoProfile -STA -File scripts/export_final_paper.ps1
python -m scripts.build_final_delivery_packages
```

The saved actual dashboard screenshot is reused. To recapture it, first launch
Streamlit on port 8507, then run `node scripts/render_final_deck.cjs --dashboard`.
This executes only one ordinary dashboard analysis, not the research corpus.
Rebuild HTML afterward to embed the updated capture. Embedded font CSS and OFL
licences are already supplied; no font download is required for rebuilding.
`BROWSER_PATH` can select a Chromium executable. `RUNTIME_NODE_MODULES` is an
optional module-resolution override, not a required machine-specific path.

Word preserves native equations and editable tables. PDF export opens the saved
DOCX in a fresh Word process to avoid a known same-process COM stall. Both export
scripts must stay together. The PPTX is a faithful image export with speaker notes;
its underlying scientific content is edited in the HTML builder. PDF contains
11 main slides; PPTX also includes two optional backups. HTML navigation exposes
the backups only on request.

The old `scripts/build_submission_package.py` and `scripts/export_presentation.py`
are historical core workflows: do not use them for final delivery. The new builder
never overwrites `submission/Final_Submission.zip`. It creates new archives with
source-file hashes and excludes nested archives, environments, caches and secrets.
