# Member 1 delivery and review record

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

29 November 2026. **Member 1 technically complete and ready for team handoff.** Exact published-result reproduction has documented limitations, accepted under the user's finalization criteria. All implementation is exploratory under explicit Member 1 authorization. Academic approval is unconfirmed.

## Completed contribution and results

Verified paper Eqs. (4)-(12) and supplementary S5-S25 dependencies; transcribed units/settings with dimensional caveats; audited all 21 sheets/2,709 rows; implemented a pure exact continuous model and separate data reader; executed twelve numerical hypotheses, eight verification schedules and grid refinement; produced 29 figures and 504 method/variable error records; finalized the Member 1 report contribution and team continuation prompts. No optimizer or final comparative optimization was implemented.

Fitness/fatigue dynamics are `x'=-x/tau+k*w`; performance is intercept plus fitness minus fatigue. Both original parameter sets are `(25,10,1,2)` and `(30,5,1,2)` in `(tau1,tau2,k1,k2)` order. Main source T=128 days, A=0.0003 and bounds [0,100], [20,100], [40,100]. Exact source equation references and derived analytical solutions are in `docs/MODEL_MATHEMATICS.md`.

Zero/constant-load experiment errors are <=9.1e-13 a.u. Independent ODE checks passed. Final automated evidence: 62 passed, 1 strict expected failure for unresolved continuous-source agreement, zero ordinary failures/errors and zero ordinary skips. Source hashes match pre-implementation fingerprints and remain unchanged. All 29 figures were visually reviewed in contact sheets, with representative full-size inspection.

The shared method exactly propagates the continuous equations for explicitly held/linear loads. Recommended future optimizer convention is left-held nodal control. Source primary comparisons explicitly use right holding. The public API does not shift controls or reproduce impulse recurrences silently. See `docs/NUMERICAL_VALIDATION.md` for all errors and tolerance rationale.

Outstanding source findings include traditional load/state taper incompatibility, lower-bound residuals, possible initial-load counting in published beta, a Table S2/Sheet 19 terminal mismatch, an isolated Sheet 20 identity error and residual shifted-interpolation OCT errors. These prevent an exact source-reproduction claim but do not block Member 1 technical completion.

## Final review and primary configuration

Member 1 is technically complete and ready for team handoff under the user's finalization acceptance criteria: correct mathematics, verified simulation/data pipeline, quantified source discrepancies and consistent future numerical conventions. Exact workbook reproduction is not an acceptance requirement. Academic approval and final submission readiness remain separate and unconfirmed.

No equation, parameter, propagation or data-value processing bug was found. The confirmed handoff issue was workstation paths in saved test logs; portable evidence generation removes those paths while preserving raw logs locally. The export-directory guard was defensively hardened with case-insensitive comparisons and checks for `RAW` and `REFERENCES`. Windows already canonicalizes those existing aliases, so this hardening is not claimed as a reproduced processing defect. The simulator API and correct equations are unchanged.

Primary configuration: daily 0..128 days, 129 nodes and 128 left-held interval decisions; zero source initial states; exact propagation; final bookkeeping load copies the preceding effective interval. Both optimizers must use this convention unless an experimental modification is explicitly approved. Source right-held and shifted-interpolation comparisons remain diagnostic only.

Recommended main-report figures: `athlete_1_verification_constant50.png` and `athlete_1_oct_lb0.png`. Recommended tables: the compact verification-results and six-scenario error tables in the report, backed by `verification_experiments.csv` and `numerical_method_errors.csv`. Keep the published-table audit and remaining plots as supplemental evidence. All 29 original figures and unique numerical evidence are retained.

Regenerate research outputs with `.venv\Scripts\python -m scripts.member_1_analysis`; regenerate the full test evidence and publication checks with `.venv\Scripts\python -m scripts.member_1_checks`. The latter runs `python -m pytest`, preserves local raw logs under ignored scratch and writes portable summary/JUnit/review artifacts. The separately marked reproduction test retains its original tolerance and strict xfail behavior.

## Repository tree

```text
AGENTS.md, README.md, requirements.txt, requirements-member1-lock.txt, pytest.ini
src/
  __init__.py, model.py, data_loader.py
  baseline.py, improvement.py, evaluation.py  (unchanged placeholders)
scripts/member_1_analysis.py, member_1_checks.py
tests/test_member_1_model.py, test_member_1_data.py, test_member_1_reproduction.py
docs/
  PROJECT_OVERVIEW.md, MEMBER_1.md, MEMBER_2.md, MEMBER_3.md
  INTEGRATION.md, DECISIONS.md, PROGRESS.md, DATA_INVENTORY.md
  MODEL_MATHEMATICS.md, NUMERICAL_VALIDATION.md
  MEMBER_1_HANDOFF.md, MEMBER_1_DELIVERY.md
data/raw/Supplementary data.xlsx  (unchanged)
data/processed/member_1/reference_trajectories.csv, scenario_catalog.json
results/figures/member_1/  (29 PNGs)
results/tables/member_1/  (audit, errors, trajectories, verification, tests, manifest)
report/member_1.md
references/  (all originals and provenance unchanged)
notebooks/  (reserved)
.venv/ and tmp/  (local ignored runtime/scratch)

```

## Modified files

- `AGENTS.md`
- `README.md`
- `docs/PROJECT_OVERVIEW.md`
- `docs/MEMBER_1.md`
- `docs/INTEGRATION.md`
- `docs/DATA_INVENTORY.md`
- `docs/DECISIONS.md`
- `docs/PROGRESS.md`
- `src/model.py`
- `src/__init__.py`

## Created code, configuration and documents

- `src/data_loader.py`
- `scripts/member_1_analysis.py`
- `scripts/member_1_checks.py`
- `tests/test_member_1_reproduction.py`
- `pytest.ini`
- `tests/test_member_1_model.py`
- `tests/test_member_1_data.py`
- `requirements-member1-lock.txt`
- `report/member_1.md`
- `docs/MODEL_MATHEMATICS.md`
- `docs/NUMERICAL_VALIDATION.md`
- `docs/MEMBER_1_HANDOFF.md`
- `docs/MEMBER_1_DELIVERY.md`

## Generated artifacts

- `data/processed/member_1/reference_trajectories.csv`
- `data/processed/member_1/scenario_catalog.json`
- `results/tables/member_1/delivery_checks.json`
- `results/tables/member_1/environment.txt`
- `results/tables/member_1/git_status.txt`
- `results/tables/member_1/grid_refinement.csv`
- `results/tables/member_1/implied_impulse_loads.csv`
- `results/tables/member_1/numerical_method_errors.csv`
- `results/tables/member_1/published_table_comparison.csv`
- `results/tables/member_1/pytest_results.xml`
- `results/tables/member_1/pytest_summary.txt`
- `results/tables/member_1/run_manifest.json`
- `results/tables/member_1/sheet_inventory.csv`
- `results/tables/member_1/simulated_trajectories.csv`
- `results/tables/member_1/verification_experiments.csv`
- `results/figures/member_1/athlete_1_extra_no_oct_1.png`
- `results/figures/member_1/athlete_1_extra_no_oct_2.png`
- `results/figures/member_1/athlete_1_extra_no_oct_3.png`
- `results/figures/member_1/athlete_1_extra_no_oct_4.png`
- `results/figures/member_1/athlete_1_oct_a0p0001.png`
- `results/figures/member_1/athlete_1_oct_a0p0001_load.png`
- `results/figures/member_1/athlete_1_oct_a0p001.png`
- `results/figures/member_1/athlete_1_oct_a0p001_load.png`
- `results/figures/member_1/athlete_1_oct_a0p01.png`
- `results/figures/member_1/athlete_1_oct_a0p1.png`
- `results/figures/member_1/athlete_1_oct_a1.png`
- `results/figures/member_1/athlete_1_oct_lb0.png`
- `results/figures/member_1/athlete_1_oct_lb0_table_s2.png`
- `results/figures/member_1/athlete_1_oct_lb20.png`
- `results/figures/member_1/athlete_1_oct_lb40.png`
- `results/figures/member_1/athlete_1_traditional.png`
- `results/figures/member_1/athlete_1_traditional_table2.png`
- `results/figures/member_1/athlete_1_verification_alternating.png`
- `results/figures/member_1/athlete_1_verification_constant50.png`
- `results/figures/member_1/athlete_1_verification_recovery.png`
- `results/figures/member_1/athlete_1_verification_zero.png`
- `results/figures/member_1/athlete_2_oct_lb0.png`
- `results/figures/member_1/athlete_2_oct_lb20.png`
- `results/figures/member_1/athlete_2_oct_lb40.png`
- `results/figures/member_1/athlete_2_traditional.png`
- `results/figures/member_1/athlete_2_verification_alternating.png`
- `results/figures/member_1/athlete_2_verification_constant50.png`
- `results/figures/member_1/athlete_2_verification_recovery.png`
- `results/figures/member_1/athlete_2_verification_zero.png`

CSV tables contain all full numerical values; the Markdown report uses rounded presentation values. `simulated_trajectories.csv` is newly computed output and must not be mistaken for the processed source trajectories. Missing source states remain missing in the source export, even though the model can calculate new states for that schedule.

## Run and use

```powershell
.venv\Scripts\python -m scripts.member_1_analysis
.venv\Scripts\python -m pytest
```

New environments can use Python 3.12 with `requirements-member1-lock.txt` installed in a local venv. Jupyter is not required for this execution. API: `simulate(time, training_load, parameters, initial_state, numerical_settings)`. Every unit/convention is explicit. A minimal complete example and data-loading instructions are in `docs/MEMBER_1_HANDOFF.md` and `docs/INTEGRATION.md`.

## Readiness and remaining review

The shared simulator and data API are ready for Members 2/3 technical reuse. Their algorithms remain unimplemented and require separately authorized work, matching shared settings and contract review. Improvement choice, constraint values, solver and final comparison require team confirmation. Instructor/reference approval, healthcare eligibility and individual assessment arrangement remain unconfirmed. The user explicitly accepted quantified reproduction limitations in the finalization request. No additional reproduction investigation is required for Member 1 handoff unless a genuine defect or new evidence warrants it.

## Publication review

Research outputs are ready for review as publication candidates: code, tests, report/docs, original evidence, processed source data and the deliberate result tables/figures. No local environment, cache or scratch files are publication candidates under the existing ignore rules. Portable test evidence removes workstation paths and hostnames while raw local logs remain in ignored scratch. The checks script verifies unchanged protected member files, source fingerprints, the active branch, Markdown links and absence of staged files. Review results are in `delivery_checks.json`; no publication action is performed.

## Git

Work remains on `member-1-model`. Existing tracked files have working-tree modifications and new artifacts are untracked; nothing was staged, committed, pushed, merged or switched. The final status snapshot is saved in `results/tables/member_1/git_status.txt`. Member 2/3 modules, their role guides, original requirements and all original references/raw data remain unchanged.
