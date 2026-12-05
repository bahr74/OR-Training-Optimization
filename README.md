# Team 4 — Optimal Training Load and Fatigue Management

An Operations Research in Healthcare mini research project: original optimal
control/FBSM, constrained SLSQP and five decision-support extensions.

| Student | ID | Documented contribution |
| --- | --- | --- |
| Ahmed Attay Kamal | 1230011 | Traditional training, FBSM, analytical baseline verification |
| Ali Mahmoud Ahmed | 1230338 | Constrained SLSQP, evaluation, comparisons and figures |
| Ahmed Hassan Bahr | 2210002 | Model, source/data analysis, simulator and integration |

Team 4, the reference and OCT/Python–SciPy methodology are approved according to
the owner-supplied instructor record. Bonus work is joint integration; no new
individual allocation is inferred. Academic approval is not clinical validation.

Reference: Yi Yang and Che-Yu Lin (2025), *Feasibility of Using Optimal Control
Theory and Training-Performance Model to Design Optimal Training Programs for
Athletes*, DOI https://doi.org/10.32604/cmes.2025.064459.
Repository: https://github.com/bahr74/OR-Training-Optimization
Protected core: `v1.0-core`, commit `3f73f602d314c727fb08a0e3d6dac28b8ee071da`.

## Inspect the delivered results

The final paper, offline HTML, PDF and faithful PPTX are under `report/exports/`
in the repository, and at the top level of the delivery archive. HTML is the
primary editable deck. PPTX contains full-slide images and speaker notes;
edit its content via `scripts/build_final_presentation.py` and re-export.
`report/presentation_guide.md` gives 11 slides / ten minutes and two backups.

Run these commands from the repository root, or `Source_Code` after extraction:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-member1-lock.txt
python -m pip install -c requirements-member1-lock.txt -r requirements-bonus.txt
python -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open the local URL printed by Streamlit (normally http://127.0.0.1:8501).
Choose a method and click **Run analysis**. Models and corrected synthetic data
are supplied. No retraining or publisher workbook is needed for this inspection.
Only load the trusted supplied joblib model; do not deserialize unknown models.

## Tests and optional full reproduction

```powershell
python -m pytest tests/test_member_1_model.py tests/test_bonus_dashboard.py::test_dashboard_load_and_supported_slsqp_run tests/test_bonus_dashboard.py::test_dashboard_reports_unsupported_traditional_horizon -q
# Download the omitted official supplement and restore the adjacent article:
python -m scripts.fetch_research_inputs --download
python -m scripts.prepare_sources
python -m pytest -q
```

Recorded full verification: **286 passed, 1 strict expected failure**, no
unexpected failures/warnings/skips. The xfail deliberately records unresolved
continuous-model versus publisher-workbook reproduction. Fresh delivery smoke:
**56 passed**. These are separate runs. Full tests/source-workbook analyses in
the distribution require the supplementary download first. Missing files must
not be mistaken for the documented expected numerical discrepancy.

Optional experiment regeneration below writes outputs; use a separate extracted
copy to preserve delivered evidence. These commands were **not** run during final
document production:

```powershell
python -m scripts.member_1_analysis
python -m scripts.member_2_analysis
python -m scripts.member_3_validation
python -m scripts.member_3_scenarios
python -m scripts.member_3_analysis
python -m scripts.member_3_figures
python -m scripts.bonus_analysis --section all
# Reuse corrected labels; this intentionally refits/evaluates models:
python -m scripts.train_surrogate --reuse-dataset --timing-repetitions 3
```

`docs/REPRODUCIBILITY.md` covers scientific reproduction and separate document tools.
`docs/REDISTRIBUTION.md` gives official download URLs, attribution and omitted inputs.

## Files and important functions

| Path | Role |
| --- | --- |
| `src/model.py` | `athlete_parameters`, `simulate`: exact shared state propagation |
| `src/baseline.py` | `traditional_training_load`, `solve_fbsm`: original baselines |
| `src/improvement.py` | Constrained SLSQP and affine state-response formulation |
| `src/evaluation.py` | Independent metrics and constraint violations |
| `src/bonus/` | `pareto_frontier`, `solve_robust`, `execute_training`, AI features/repair |
| `app.py` | Eight-method local dashboard; explicit runs and CSV download |
| `scripts/` | Experiments, validation, saved-data figures and document/package builders |
| `data/processed/bonus/`, `results/models/` | Corrected synthetic data and saved models |
| `results/tables/`, `results/figures/` | Saved scientific evidence; final plots are separate |
| `tests/`, `docs/validation/` | Tests, full-suite record and final QA |
| `report/`, `docs/` | Concise paper, individual contributions, theory and review guides |
| `references/SOURCES.md` | Immutable source fingerprints and provenance |

Moderate constraints reduce peak modeled fatigue 27.27%/23.56% while reducing
terminal performance 30.43%/31.05%. Robust schedules protect only tested scenarios.
Raw Ridge/MLP predictions are 0/27 feasible; LP repair plus SLSQP is 27/27 feasible.
The measured warm-start time saving is local and modest, not an AI replacement
for numerical optimization. All source and generated training data are simulated.
No physiological validation, medical safety or injury-prevention benefit is proved.

New packages: `submission/Team_4_OR_Final_Submission.zip` and
`review_package/OR_Final_Review_Package.zip`. The protected old
`submission/Final_Submission.zip` is historical and unchanged. New archives exclude
unclearly licensed publisher supplementary inputs and complete normalized workbook
copies, environments, caches, credentials and nested ZIPs. The article is included
under CC BY 4.0. See `docs/FINAL_SUBMISSION.md` for coverage and final QA.
