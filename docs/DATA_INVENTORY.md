# Supplementary workbook: verified Member 1 inventory

> Current status — 4 December 2026 final delivery: Team 4, the Yang–Lin
> reference and OCT/Python–SciPy methodology are instructor-approved according
> to the owner-supplied approval table. Earlier dated pending-approval statements
> below are historical and superseded. Clinical validation remains unestablished.
> The final paper and HTML deck now integrate the authorized bonus work; see
> `docs/FINAL_SUBMISSION.md` (repository-relative path) for current deliverables.

Inspected and processed on 29 November 2026. The original workbook contains **simulated outputs**, not measurements from athletes. All 21 sheets were read programmatically. Original source SHA-256 hashes match the pre-implementation record and remain unchanged after processing; see `results/tables/member_1/run_manifest.json` and `references/SOURCES.md`.

All sheets contain 129 observations, source rows 4-132, time 0-128 days inclusive, with exactly one-day spacing. No duplicate times or duplicate complete observations were found within a sheet. No populated trajectory fields have missing values. Structurally absent states are exported as missing, never estimated. Repeated trajectories across sheets are retained with their distinct source provenance: Sheet 17 repeats Sheet 2; Sheet 12 repeats the corresponding columns of Sheet 1; Sheets 8/10 and 9/11 duplicate their load series.

Normalized units: `time_days` = days, `training_load_pct` = percentage points on a 0-100 scale, `fitness`, `fatigue`, `performance` = arbitrary model units. Original header strings, original A1 descriptions, figure/table associations, athlete, A and bounds are retained in `data/processed/member_1/scenario_catalog.json`. The workbook's used dimensions include empty formatting; only numeric-time source rows are observations.

## Scenario map

| source_sheet | scenario_id | athlete_id | figure | table | A | lower_bound_pct |
| --- | --- | --- | --- | --- | --- | --- |
| Sheet 1 | athlete_1_traditional | athlete_1 | 1 | 1 | unavailable | unavailable |
| Sheet 2 | athlete_1_oct_lb0 | athlete_1 | 2 | 1 | 0.0003 | 0 |
| Sheet 3 | athlete_1_oct_lb20 | athlete_1 | 3 | 1 | 0.0003 | 20 |
| Sheet 4 | athlete_1_oct_lb40 | athlete_1 | 4 | 1 | 0.0003 | 40 |
| Sheet 5 | athlete_1_oct_a1 | athlete_1 | 5 | unavailable | 1 | 0 |
| Sheet 6 | athlete_1_oct_a0p1 | athlete_1 | 6 | unavailable | 0.1 | 0 |
| Sheet 7 | athlete_1_oct_a0p01 | athlete_1 | 7 | unavailable | 0.01 | 0 |
| Sheet 8 | athlete_1_oct_a0p0001_load | athlete_1 | 8 | unavailable | 0.0001 | 0 |
| Sheet 9 | athlete_1_oct_a0p001_load | athlete_1 | 9 | unavailable | 0.001 | 0 |
| Sheet 10 | athlete_1_oct_a0p0001 | athlete_1 | unavailable | 2 | 0.0001 | 0 |
| Sheet 11 | athlete_1_oct_a0p001 | athlete_1 | unavailable | 2 | 0.001 | 0 |
| Sheet 12 | athlete_1_traditional_table2 | athlete_1 | unavailable | 2 | unavailable | unavailable |
| Sheet 13 | athlete_2_traditional | athlete_2 | S1 | S1 | unavailable | unavailable |
| Sheet 14 | athlete_2_oct_lb0 | athlete_2 | S2 | S1 | 0.0003 | 0 |
| Sheet 15 | athlete_2_oct_lb20 | athlete_2 | S3 | S1 | 0.0003 | 20 |
| Sheet 16 | athlete_2_oct_lb40 | athlete_2 | S4 | S1 | 0.0003 | 40 |
| Sheet 17 | athlete_1_oct_lb0_table_s2 | athlete_1 | unavailable | S2 | 0.0003 | 0 |
| Sheet 18 | athlete_1_extra_no_oct_1 | athlete_1 | S5 | S2 | unavailable | unavailable |
| Sheet 19 | athlete_1_extra_no_oct_2 | athlete_1 | S6 | S2 | unavailable | unavailable |
| Sheet 20 | athlete_1_extra_no_oct_3 | athlete_1 | S7 | S2 | unavailable | unavailable |
| Sheet 21 | athlete_1_extra_no_oct_4 | athlete_1 | S8 | S2 | unavailable | unavailable |

## Per-sheet numeric summary

| source_sheet | available_variables | load_min_pct | load_max_pct | daily_sum_pct | performance_terminal |
| --- | --- | --- | --- | --- | --- |
| Sheet 1 | performance,fitness,fatigue,training_load_pct | 0 | 100 | 12390 | 597.916167 |
| Sheet 2 | performance,fitness,fatigue,training_load_pct | 0 | 99.9969514 | 8018.36412 | 866.140209 |
| Sheet 3 | performance,fitness,fatigue,training_load_pct | 0 | 99.9992378 | 8341.64813 | 777.985756 |
| Sheet 4 | performance,fitness,fatigue,training_load_pct | 0 | 99.9992378 | 9128.39113 | 695.274125 |
| Sheet 5 | training_load_pct | 0 | 0.102591307 | 4.65223936 | unavailable |
| Sheet 6 | training_load_pct | 0 | 1.02589272 | 46.5214707 | unavailable |
| Sheet 7 | training_load_pct | 0 | 10.258899 | 465.21343 | unavailable |
| Sheet 8 | training_load_pct | 0 | 99.9969514 | 10373.9986 | unavailable |
| Sheet 9 | training_load_pct | 0 | 99.9969514 | 4639.64556 | unavailable |
| Sheet 10 | performance,training_load_pct | 0 | 99.9969514 | 10373.9986 | 917.148169 |
| Sheet 11 | performance,training_load_pct | 0 | 99.9969514 | 4639.64556 | 634.768666 |
| Sheet 12 | performance,training_load_pct | 0 | 100 | 12390 | 597.916167 |
| Sheet 13 | performance,fitness,fatigue,training_load_pct | 0 | 100 | 12390 | 2012.42825 |
| Sheet 14 | performance,fitness,fatigue,training_load_pct | 0 | 99.996956 | 10299.997 | 2079.93368 |
| Sheet 15 | performance,fitness,fatigue,training_load_pct | 0 | 99.999239 | 10380.2319 | 2045.02998 |
| Sheet 16 | performance,fitness,fatigue,training_load_pct | 0 | 99.999239 | 10614.3402 | 2012.51766 |
| Sheet 17 | performance,fitness,fatigue,training_load_pct | 0 | 99.9969514 | 8018.36412 | 866.140209 |
| Sheet 18 | performance,fitness,fatigue,training_load_pct | 0 | 100 | 12800 | 433.431887 |
| Sheet 19 | performance,fitness,fatigue,training_load_pct | 0 | 100 | 6500 | 524.083296 |
| Sheet 20 | performance,fitness,fatigue,training_load_pct | 0 | 99.21875 | 9550 | 476.371405 |
| Sheet 21 | performance,fitness,fatigue,training_load_pct | 0 | 100 | 11150 | 606.403705 |

Full machine-readable per-sheet findings are in `results/tables/member_1/sheet_inventory.csv`: observation count, time spacing/range, duplicate counts, missing counts, every available variable's initial/terminal values, bounds/violations, performance identity and three load integral conventions. All available variables and loads start at zero. The following records retain original headers and terminal values for every sheet.

### Sheet 1: athlete_1_traditional

The raw data for producing Figure 1 and the data for the condition "w/o using OCT" in Table 1

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 25; performance = 597.916166777; fitness = 2191.28193348; fatigue = 1593.3657667.

### Sheet 2: athlete_1_oct_lb0

The raw data for producing Figure 2 and the data for the condition "w/ using OCT, 0≦w(t)≦100" in Table 1

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = 866.140208549; fitness = 1445.70734763; fatigue = 579.567139078.

### Sheet 3: athlete_1_oct_lb20

The raw data for producing Figure 3 and the data for the condition "w/ using OCT, 20≦w(t)≦100" in Table 1

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 19.9998474121; performance = 777.985756438; fitness = 1630.86883574; fatigue = 852.883079301.

### Sheet 4: athlete_1_oct_lb40

The raw data for producing Figure 4 and the data for the condition "w/ using OCT, 40≦w(t)≦100" in Table 1

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 39.9996948242; performance = 695.274125332; fitness = 1829.10547864; fatigue = 1133.83135331.

### Sheet 5: athlete_1_oct_a1

The raw data for producing Figure 5

Original columns: `time_days`: Time (days); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = unavailable; fitness = unavailable; fatigue = unavailable.

### Sheet 6: athlete_1_oct_a0p1

The raw data for producing Figure 6

Original columns: `time_days`: Time (days); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = unavailable; fitness = unavailable; fatigue = unavailable.

### Sheet 7: athlete_1_oct_a0p01

The raw data for producing Figure 7

Original columns: `time_days`: Time (days); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = unavailable; fitness = unavailable; fatigue = unavailable.

### Sheet 8: athlete_1_oct_a0p0001_load

The raw data for producing Figure 8

Original columns: `time_days`: Time (days); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = unavailable; fitness = unavailable; fatigue = unavailable.

### Sheet 9: athlete_1_oct_a0p001_load

The raw data for producing Figure 9

Original columns: `time_days`: Time (days); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = unavailable; fitness = unavailable; fatigue = unavailable.

### Sheet 10: athlete_1_oct_a0p0001

The raw data for producing the data for the condition "w/ using OCT, A=0.0001" in Table 2

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = 917.148168869; fitness = unavailable; fatigue = unavailable.

### Sheet 11: athlete_1_oct_a0p001

The raw data for producing the data for the condition "w/ using OCT, A=0.001" in Table 2

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = 634.768666021; fitness = unavailable; fatigue = unavailable.

### Sheet 12: athlete_1_traditional_table2

The raw data for producing the data for the condition "w/o using OCT" in Table 2

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 25; performance = 597.916166777; fitness = unavailable; fatigue = unavailable.

### Sheet 13: athlete_2_traditional

The raw data for producing Figure S1 and the data for the condition "w/o using OCT" in Table S1

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 25; performance = 2012.42824821; fitness = 2691.43627875; fatigue = 679.008030537.

### Sheet 14: athlete_2_oct_lb0

The raw data for producing Figure S2 and the data for the condition "w/ using OCT, 0≦w(t)≦100" in Table S1

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = 2079.93368029; fitness = 2487.15581013; fatigue = 407.222129848.

### Sheet 15: athlete_2_oct_lb20

The raw data for producing Figure S3 and the data for the condition "w/ using OCT, 20≦w(t)≦100" in Table S1

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 19.9998474121; performance = 2045.02997744; fitness = 2570.8195193; fatigue = 525.789541864.

### Sheet 16: athlete_2_oct_lb40

The raw data for producing Figure S4 and the data for the condition "w/ using OCT, 40≦w(t)≦100" in Table S1

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 39.9996948242; performance = 2012.51765619; fitness = 2656.85599881; fatigue = 644.33834262.

### Sheet 17: athlete_1_oct_lb0_table_s2

The raw data for producing the data for the condition "w/ using OCT, 0≦w(t)≦100" in Table S2

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 0; performance = 866.140208549; fitness = 1445.70734763; fatigue = 579.567139078.

### Sheet 18: athlete_1_extra_no_oct_1

The raw data for producing Figure S5 and the data for the condition "w/o using OCT, No. 1" in Table S2

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 100; performance = 433.431887376; fitness = 2535.09247411; fatigue = 2101.66058673.

### Sheet 19: athlete_1_extra_no_oct_2

The raw data for producing Figure S6 and the data for the condition "w/o using OCT, No. 2" in Table S2

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 1.5625; performance = 524.083295958; fitness = 868.070237354; fatigue = 343.986941396.

### Sheet 20: athlete_1_extra_no_oct_3

The raw data for producing Figure S7 and the data for the condition "w/o using OCT, No. 3" in Table S2

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 50; performance = 476.371405047; fitness = 1681.77594578; fatigue = 1206.40454073.

### Sheet 21: athlete_1_extra_no_oct_4

The raw data for producing Figure S8 and the data for the condition "w/o using OCT, No. 4" in Table S2

Original columns: `time_days`: Time (days); `performance`: Performance (arbitray units); `fitness`: Fitness (arbitray units); `fatigue`: Fatigue (arbitray units); `training_load_pct`: Training load (%).

Terminal values: training_load_pct = 50; performance = 606.403704673; fitness = 1956.72371361; fatigue = 1350.32000893.


## Discrepancies and numerical evidence

1. **Day zero:** all 21 sheets store a zero load at time zero, even when the nominal minimum is 20 or 40. These values remain unchanged. With right-held interval loads, index zero is an unused placeholder. This does not prove that the publisher used right holding.
2. **Bound deviations:** Sheets 3/15 reach approximately 19.99984741, and Sheets 4/16 approximately 39.99969482. Maximum below-bound discrepancies after day zero are about 0.00015259 and 0.00030518 percentage points. There are no upper-bound excesses. No clipping was performed. These are source diagnostics, not accepted optimizer feasibility tolerances.
3. **Performance identity:** in 12 of the 13 full-state sheets, maximum `abs(p-f+u)` is below `1.1e-11` a.u. Sheet 20 has exactly one exception: B132 (day 128) is 476.371405046751, one unit above `fitness-fatigue` (475.37140504675). Its other rows satisfy the identity within roundoff. The one-unit residual is preserved.
4. **Traditional schedules:** Sheets 1/13 start with day-one fitness/fatigue 100/200. This agrees with a right-applied daily impulse recurrence, but not exact continuous constant-load integration. For days 1-120 their states agree with the impulse model to roundoff. The workbook's last eight loads are `[85,75,60,50,40,30,25,25]`; the paper's linear taper gives `[91.25,82.5,73.75,65,56.25,47.5,38.75,30]`. The fatigue-implied impulse loads follow the paper taper to roundoff. Fitness-implied loads agree through day 125, then diverge in the last three days, differently for each athlete. Thus replacing workbook loads by the paper taper cannot explain all traditional states. Sheet 12 repeats the performance/load columns of Sheet 1. See the row-level implied-load table.
5. **Extra no-OCT cases:** fitness and fatigue in Sheets 18-21 match `x_i=exp(-1/tau)*x_(i-1)+k*w_i` with errors below `8e-12` a.u. Their performance also matches except the Sheet 20 terminal identity anomaly. This recurrence is a discrete impulse-response model, not exact propagation of constant continuous forcing.
6. **OCT cases:** a deliberately labeled hypothesis shifts nodal controls to `[w1,w2,...,w128,w128]`, then uses linear interpolation on the unchanged time grid. It reduces performance errors substantially: Sheet 2 RMSE is about 0.00858244 rather than 8.35784 a.u. for continuous right holding; Sheet 14 RMSE is about 0.0380536 rather than 8.82799. The maximum state errors remain about 0.07213 and 0.08799 a.u. respectively. RK4 on the same shifted interpolation leaves similar residuals. Neither hypothesis establishes the publisher's exact internal method. No control shift is applied silently by the public API.
7. **Cumulative load:** right interval sums equal ordinary daily sums here because spacing is one day and day-zero load is zero. These explain integer beta entries to display precision except the four positive-minimum cases. For those four, daily sum **plus nominal minimum** rounds to the published beta: this is compatible with counting a nonzero initial load in the table, but differs from the stored day-zero value. It is a hypothesis, not a data correction or proof. Left sums and trapezoidal integration generally do not explain the tables. Cases whose terminal load is zero cannot distinguish these conventions by totals alone.
8. **Published tables:** Table S2 gives performance 527 for No. 2, but Sheet 19 ends at 524.083295957833. The difference exceeds integer rounding. Several efficiency coefficients also fail display-precision agreement with the workbook's terminal performance divided by its daily sum (Sheets 4,15,16,19,20). Published rounded alpha/beta ratios and the plus-minimum hypothesis explain some but not all differences. All published numbers and differences are retained in `results/tables/member_1/published_table_comparison.csv`.

These findings provide evidence about conventions and inconsistencies; they do not establish author intent, clinical effectiveness or exact reproduction of all results.

## Processing policy

The reusable reader `src/data_loader.py` normalizes names only. It preserves numeric source values, day-zero values, bound deviations and absent states. Each row includes workbook, sheet, Excel row and cell range. It rejects formulas instead of trusting potentially stale cached values. CSV exports use 17 significant digits; exact decimal-to-float round trips are tested. No averaging, clipping, imputation or deduplication is performed. The catalog is deterministic and retains each source-sheet identity. Source observations remain distinct from the newly simulated states in the results tables.
