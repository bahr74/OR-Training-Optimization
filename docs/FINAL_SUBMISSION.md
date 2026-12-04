# Final submission record

Final integration: 4 December 2026, `final-review-bonus`.
Deadline: 28 December 2026 (week 11).

All three technical contributions are implemented and integrated. The final
correction affects the continuous S25 diagnostic horizon, not the production
model, FBSM, SLSQP or stored primary results. See `docs/FINAL_VALIDATION.md` and
`results/tables/final_integration/verification.json` for current checks.
Earlier technical integration was merged in f462101; these final corrections
remain local and uncommitted as requested.

## University requirements and package

The university statement, `references/OR Final Project.pdf`, requires an
individual healthcare mini research paper, an approved 2025/2026 reference
before implementation, a baseline, a meaningful individual improvement,
comparison, Python code and the main reference. The local archive is
`submission/Final_Submission.zip`.

| Item | Location | Submission role |
| --- | --- | --- |
| Research paper | `report/exports/Mini_Research_Paper.pdf` | Mandatory paper component; consolidated authorship still requires instructor acceptance |
| Python source | `Python_Source_Code.zip` inside the submission ZIP | Mandatory code; includes inputs, evidence, tests and instructions |
| Main reference | `references/Yang_Lin_2025.pdf` | Mandatory reference; copied to the package root |
| Editable manuscript | `report/exports/Mini_Research_Paper.docx` | Optional supporting material |
| Presentation | `report/exports/Project_Presentation.pptx` | Optional supporting material |
| Manuscript source | `report/final_paper.md` | Included inside source archive |
| Individual reports | `report/member_1.md`, `report/member_2.md`, `report/member_3.md` | Contribution evidence; not proof that joint submission is permitted |
| Defense guide | `report/defense_notes.md` | Included inside source archive |
| Source provenance | `references/SOURCES.md` | Original fingerprints, URLs, attribution and rights |
| Original inputs | `references/` and `data/raw/` | All five immutable files retained, including ignored publisher ZIP |
| Processed data/results | `data/processed/`, `results/` | Supporting numerical evidence and figures |
| Setup | `README.md`, `docs/REPRODUCIBILITY.md` | Windows execution instructions |

The builder (`python -m scripts.build_submission_package`) excludes virtual
environments, caches, temporary files, credentials and Git metadata through an
explicit file allowlist. Outer-file SHA-256 checksums are included. No upload
or external submission is performed. Confirm applicable supplementary-asset
and university-statement redistribution permissions before external sharing;
the local archive does not create new rights.

## Reproducibility and current technical checks

- Research dependencies: `requirements-member1-lock.txt`.
- Final research environment: Python 3.12.10; historical Member 3 results used
  Python 3.13.3. Exact versions remain in the corresponding manifests.
- Optional export dependencies: `requirements-documents.txt`, plus desktop
  Word for the formatted Word/PDF exporter.
- Five source hashes, archive CRC and extracted-member identity verified.
- 255 passing regression tests, one preserved strict expected failure;
  zero unexpected failures, warnings or skips.
- 24/24 original-problem solver-validation trials passed.
- 40/40 scenarios accepted; 36/36 matched comparisons available;
  22/22 nested-objective checks passed.
- All active constraints satisfy their declared tolerances.
- Nine Member 3 figures refreshed in PNG and SVG with larger labels.
- Production modules and the stored primary-results CSV are unchanged.

Use the complete instructions in `docs/REPRODUCIBILITY.md`, including source
bootstrapping for a clean clone. The original publisher ZIP is intentionally
ignored by Git but included unchanged in the local source package. Missing or
altered sources cause a failure, not a relaxed integrity check.

## Export verification

Current native Office opening, rendering, structural counts and visual checks
are recorded in `docs/FINAL_VALIDATION.md`. These checks establish local file
compatibility, not universal rendering on other Office versions or systems.
The editable Word file preserves native mathematics; slides preserve editable
tables and speaker notes. Existing report/presentation design is retained.

## Human decisions still required

1. Establish the instructor/reference approval status; approval required before
   implementation cannot be retroactively claimed from technical completion.
2. Confirm that the athlete-training topic meets healthcare-course eligibility.
3. Confirm team acceptance of the exploratory fatigue, recovery and load-change
   thresholds used in the final experiments.
4. Confirm permission for the individual/team submission arrangement. The
   consolidated manuscript does not by itself meet an individual-paper rule.
5. Confirm attribution/redistribution permissions and final identity details
   before externally submitting the selected files.

No measured athlete data, physiological fatigue validation, clinical outcomes,
injury prevention or clinically established safety thresholds are demonstrated.
Mathematical correctness, approximate publisher-result reproduction and clinical
effectiveness remain separate. The strict source-reproduction diagnostic and
documented workbook anomalies are deliberately retained.
