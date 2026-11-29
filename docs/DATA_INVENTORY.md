# Supplementary workbook inventory

Inspected on 29 November 2026 using Python standard-library ZIP/XML reading; no packages installed and no source file resaved. This is a structural inventory, not a reproduction experiment.

Source: `data/raw/Supplementary data.xlsx`, extracted byte-for-byte from the official publisher archive. It contains simulation outputs, not measurements from real athletes. All 21 worksheets were inspected for descriptions, headers, numeric time entries and auxiliary cells.

## Worksheet map

Descriptions below are copied from cell A1; preserve publisher wording and typos in original files. Row 3 contains headers, and rows 4-132 contain 129 numeric time samples from 0 to 128 on every sheet.

| Sheet | A1 source description | Trajectory columns | XML used range |
| --- | --- | --- | --- |
| Sheet 1 | The raw data for producing Figure 1 and the data for the condition "w/o using OCT" in Table 1 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E138 |
| Sheet 2 | The raw data for producing Figure 2 and the data for the condition "w/ using OCT, 0≦w(t)≦100" in Table 1 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 3 | The raw data for producing Figure 3 and the data for the condition "w/ using OCT, 20≦w(t)≦100" in Table 1 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 4 | The raw data for producing Figure 4 and the data for the condition "w/ using OCT, 40≦w(t)≦100" in Table 1 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 5 | The raw data for producing Figure 5 | A: Time (days), B: Training load (%) | A1:E132 |
| Sheet 6 | The raw data for producing Figure 6 | A: Time (days), B: Training load (%) | A1:E132 |
| Sheet 7 | The raw data for producing Figure 7 | A: Time (days), B: Training load (%) | A1:E132 |
| Sheet 8 | The raw data for producing Figure 8 | A: Time (days), B: Training load (%) | A1:E132 |
| Sheet 9 | The raw data for producing Figure 9 | A: Time (days), B: Training load (%) | A1:E132 |
| Sheet 10 | The raw data for producing the data for the condition "w/ using OCT, A=0.0001" in Table 2 | A: Time (days), B: Performance (arbitray units), C: Training load (%) | A1:I132 |
| Sheet 11 | The raw data for producing the data for the condition "w/ using OCT, A=0.001" in Table 2 | A: Time (days), B: Performance (arbitray units), C: Training load (%) | A1:E132 |
| Sheet 12 | The raw data for producing the data for the condition "w/o using OCT" in Table 2 | A: Time (days), B: Performance (arbitray units), C: Training load (%) | A1:L132 |
| Sheet 13 | The raw data for producing Figure S1 and the data for the condition "w/o using OCT" in Table S1 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 14 | The raw data for producing Figure S2 and the data for the condition "w/ using OCT, 0≦w(t)≦100" in Table S1 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 15 | The raw data for producing Figure S3 and the data for the condition "w/ using OCT, 20≦w(t)≦100" in Table S1 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 16 | The raw data for producing Figure S4 and the data for the condition "w/ using OCT, 40≦w(t)≦100" in Table S1 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 17 | The raw data for producing the data for the condition "w/ using OCT, 0≦w(t)≦100" in Table S2 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 18 | The raw data for producing Figure S5 and the data for the condition "w/o using OCT, No. 1" in Table S2 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 19 | The raw data for producing Figure S6 and the data for the condition "w/o using OCT, No. 2" in Table S2 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 20 | The raw data for producing Figure S7 and the data for the condition "w/o using OCT, No. 3" in Table S2 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |
| Sheet 21 | The raw data for producing Figure S8 and the data for the condition "w/o using OCT, No. 4" in Table S2 | A: Time (days), B: Performance (arbitray units), C: Fitness (arbitray units), D: Fatigue (arbitray units), E: Training load (%) | A1:E132 |

## Auxiliary cells outside trajectory columns

No additional stored-value cells were found outside the mapped trajectory columns. XML used ranges extend beyond actual values on several sheets because of empty/formatted cells; no summary values were verified there.

## Observations requiring decisions before reproduction

- Row 1 is metadata; row 3 is the header, not the first numerical observation. XML dimensions include empty/formatted cells and are not a safe data-table shape. Import only mapped cells.
- Some sheets contain performance, fitness, fatigue and load; others only load or performance/load. Do not infer missing state columns.
- All time-zero entries inspected are zero, including load entries in positive-lower-bound cases. Keep these source values and decide their interpretation separately from solver feasibility at t=0.
- In Sheet 3, E5 is approximately 19.9998474 under a nominal lower bound of 20; in Sheet 4, E5 is approximately 39.9996948 under a bound of 40. This is an observed numerical discrepancy, not permission to clip the source data.
- Sheet 1 ends with a load of 25 at day 128 (E132), whereas paper Section 2.3 describes tapering to 30. Member 2 must investigate this source discrepancy before claiming exact reproduction. Sheet 12 also ends at 25.
- In the no-OCT sheet, day-one fitness/fatigue are 100/200. Check the source daily-update convention against the continuous equations before choosing discretization.
- Structural checks do not establish correctness of the simulations. No numerical fitting, simulation, optimization, preprocessing, or comparison experiment has run.
- A complete reader specification, scenario identifiers, numerical conventions, missing-value policy and comparison tolerances remain future Member 1 / team decisions.
