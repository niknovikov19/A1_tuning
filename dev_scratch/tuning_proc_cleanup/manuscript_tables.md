# Stage 3A — Reproduce manuscript Tables S4–S7

## Scope and existing evidence

This stage of the [first release plan](first_release.md) covers four supplementary **tables**. Figures with the same numbers already have separate examples. Paths below start at the A1_tuning repository root. The manuscript used for verification is `../A1_OUinp/doc/paper/Bkg_paper_Nov13_1.docx`.

A preliminary comparison matched all 21 current statistics in S4, all 215 pairs of error statistics in S5–S6 and all 430 numeric entries in S7 to the manuscript at its displayed precision. The tracked inputs listed below already contain the observations and fitted parameters. The permanent table examples and their independent output checks are the work to do here.

## Instructions for the implementing agent

- [x] Read [the example index](../../examples/README.md), [the data guide](../../data/README.md) and the four manuscript tables. Check that the input files below are tracked. Use the DOCX only for one-time verification. If a required source is missing, a mapping is ambiguous or a numerical discrepancy remains, record the affected table, population, column, expected and observed values below. Stop and ask the user before changing the specification or data.
- [x] Create `analysis/manuscript_tables.py` for the shared CSV writer and calculations. Keep the selection of runs, row order, filenames and command dispatch in `examples/tables/build_tables.py`. Follow the existing examples' module invocation and repository-relative paths. Use the Python standard library. See `analysis/boxplots.py` for the existing window and seed checks and `analysis/background_tuning/fit_regions.py` for high-level indexing. Avoid importing plotting dependencies or refactoring the figure code.
- [x] Implement each table according to the contracts below. Mark its checkbox only after checking the generated CSV against the manuscript. Keep any temporary comparison script under ignored `data/_temp/` or run it inline. Never copy manuscript result values into the implementation.
- [x] Write `examples/tables/README.md` in English. Include commands, input and output paths, units, row counts, the mapping from manuscript headings to CSV columns, run IDs, windows, seeds and SD conventions. Link it from `examples/README.md` in a separate tables section. Keep the PNG instructions specific to figures. Explain that the tracked data suffice for all four tables.
- [x] Complete the acceptance checks below, record evidence here and update [first_release.md](first_release.md) and [notes.md](notes.md). Leave the brief at this path for the release checks. Stop before Stage 4. Do not change other tables, regenerate reference data, run simulations, commit or publish.

## Required behavior of the permanent code

- [x] Support these commands from the repository root. With no selector generate S4 through S7 in order. Accept one optional selector from the four shown below. Provide `--help`. Reject unknown selectors. A single-table invocation must read only its own inputs and write only its own file.

```sh
python -m examples.tables.build_tables
python -m examples.tables.build_tables s4
python -m examples.tables.build_tables s5
python -m examples.tables.build_tables s6
python -m examples.tables.build_tables s7
```

- [x] Provide one function per table (`table_s4()` through `table_s7()`) in the example module. Share one rate-error calculation for S5 and S6. Create `demo_outputs/tables/` on demand, replace the corresponding CSVs on rerun and print each written path. Use UTF-8, comma separators, a single header, decimal points and one row per population. Keep all values numeric except population names. Use the explicit row orders below. Keep generated CSVs out of Git.
- [x] Validate inputs before writing each file. Reject missing populations, duplicate observations, inconsistent dimensions and nonfinite selected values. Report the source and affected key. Do not silently omit observations or substitute zeros. Read only tracked inputs. The commands must work without the manuscript, sibling repositories, archives, PKLs, simulation software or network access.

### Table S4 — Thalamic current corrections

- [x] Write `table_s4.csv` with columns `pop_name,median_nA,mean_nA,sd_nA`. Use these seven rows in order.

```text
TC HTC TCM TI TIM IRE IREM
```

Read `data/current_corrections/ibkg_ctrl_1.json`. For each population use all 15 signed values in `I_per_job[pop]` in nA. Calculate `statistics.median`, `statistics.mean` and **population** SD (`statistics.pstdev`, divisor 15). Verify the unrounded median against `I_median[pop]` with absolute tolerance 1e-12 nA. Write four decimal places. The current values already include the gain. The Hz values used in the Fig. 5E workflow are outside this calculation.

### Tables S5 and S6 — Signed firing-rate errors

- [x] Write `table_s5.csv` for 36 cortical populations in this order.

```text
IT2 IT3 ITP4 ITS4 IT5A CT5A IT5B CT5B PT5B IT6 CT6
PV2 PV3 PV4 PV5A PV5B PV6 SOM2 SOM3 SOM4 SOM5A SOM5B SOM6
VIP2 VIP3 VIP4 VIP5A VIP5B VIP6 NGF1 NGF2 NGF3 NGF4 NGF5A NGF5B NGF6
```

- [x] Write `table_s6.csv` for seven thalamic populations in this order. S4 uses a different order.

```text
TC HTC TI IRE TCM TIM IREM
```

Read the files under `data/rate_tables/`. Start each CSV with `pop_name,target_rate_hz`. For each condition below in order append two adjacent numeric columns named `<prefix>_mean_error_hz` and `<prefix>_sd_error_hz`. This gives 12 columns per table. Each pair represents one manuscript cell printed as mean ± SD.

| Table | Manuscript condition | Prefix | CSV | Exact run | t_start to t_end (s) |
| --- | --- | --- | --- | --- | --- |
| S5 | Isolated cortex, Original | original | cortex.csv | recurrent | 7–10 |
| S5 | All-surr. | all_surr | cortex.csv | unconnected | 7–10 |
| S5 | E-E surr. | ee_surr | cortex.csv | ee_surrogate | 7–10 |
| S5 | E-E faded | ee_faded | cortex.csv | ee_fading | 7–10 |
| S6 | Isolated thalamus, Original | original | thalamus.csv | recurrent_long | 200–220 |
| S6 | All-surr. | all_surr | thalamus.csv | unconnected | 7–10 |
| S6 | Corr. trial | corr_trial | thalamus.csv | individual_correction | 200–220 |
| S6 | Corr. median | corr_median | thalamus.csv | median_correction | 200–220 |
| Both, fifth condition | Thalamocortical, E-E faded (S5) or Corr. median (S6) | full_a1 | full_a1.csv | ee_fading_corrected/20s_15seeds | 15–20 |

Select by exact run and population. Require one row per seed 1000 through 1014 inclusive for every selected pair. Check both time bounds and a single consistent `target_rate` per population across seeds and conditions. Verify `rate_error` equals `rate - target_rate` within 1e-12 Hz. Exclude unrelated runs, including the 14-seed `unconnected_6s_10s` used for Fig. 2E.

Calculate the arithmetic mean and **sample** SD (`statistics.stdev`, divisor 14) of the 15 signed `rate_error` values in Hz. Round only the final two statistics to two decimal places. Preserve the target value. Do not average across populations or take absolute errors.

### Table S7 — Background search regions

- [x] Write `table_s7.csv` with 43 rows in this order.

```text
CT5A CT5B CT6 IT2 IT3 ITP4 ITS4 IT5A IT5B IT6
NGF1 NGF2 NGF3 NGF4 NGF5A NGF5B NGF6 PT5B
PV2 PV3 PV4 PV5A PV5B PV6 SOM2 SOM3 SOM4 SOM5A SOM5B SOM6
TC HTC TCM TI TIM IRE IREM VIP2 VIP3 VIP4 VIP5A VIP5B VIP6
```

Read `data/background_tuning/rate_grids/coarse_scan.csv` and the 13 tracked `data/background_tuning/fit_regions/regions_*.json` files. Match CSV `group` to the filename suffix after `regions_` and join on population name. Require one group and one saved region per population and identical population coverage. Use the saved fits directly. Do not parse experiment names, refit the grids or use the selected operating points from Table S3.

| CSV columns in order | Source and conversion |
| --- | --- |
| pop_name | CSV pop_name and JSON regions key |
| rxe_max_khz, rxi_max_khz | Independent maxima of rxe and rxi across the population's coarse rows, already in kHz |
| rxe_c_khz, rxi_c_khz, drxe_khz, drxi_khz | regions[pop] fields rxe0, rxi0, drxe, drxi respectively, divided by 1000 to convert Hz to kHz |
| slope | regions[pop].rxi_rxe_slope, dimensionless, three decimals |
| r_high_hz | params.r_levels[1] in Hz |
| alpha, beta | params.r_margins[0] and [1] respectively, dimensionless |

For a scalar high level use it for the whole group. For a list, pair it with `params.pops` in saved order before arranging the output rows. Check unique names, coverage and equal lengths. A single-population file can omit `params.pops` when the level is scalar. Preserve all saved numeric values after unit conversion.

## One-time acceptance checks for the agent

- [x] Run all five commands and check help and an invalid selector. Verify that each individual command reproduces the corresponding file byte for byte and leaves unrelated outputs untouched. Repeat the combined command in a clean temporary copy with only the required repository code and tracked inputs. Confirm that no tracked data changed.
- [x] Compare the generated files to the DOCX tables captioned S4–S7. For a temporary standard-library check, read `word/document.xml` with `zipfile` and `xml.etree.ElementTree`, concatenate text runs within each cell and verify headers before comparing. The current document uses one-based table positions 4–7. Skip one header row for S4 and S7 and three for S5 and S6. Check exact population order, counts and column meanings.
- [x] Check all 21 S4 statistics at four decimals. For S5 and S6 check 43 targets and split all 215 mean ± SD cells into 430 numeric comparisons at two decimals. For S7 compare all 430 numeric entries after unit conversion. Ignore trailing zeros and signed zero. Record every difference before considering any change. Do not alter inputs or calculations to force agreement.
- [x] Record the Python version, commands, output paths, row counts, comparison totals, discrepancies and clean-copy result below. Confirm that temporary checks and generated CSVs are absent from the proposed Git changes.

## Verification record

Verified with Python 3.8.10. Ran `python -m examples.tables.build_tables` and the four individual selectors (`s4`, `s5`, `s6`, `s7`). The outputs are in `demo_outputs/tables/`.

| File | Population rows | Numeric comparisons against the manuscript |
| --- | ---: | ---: |
| `table_s4.csv` | 7 | 21 current statistics |
| `table_s5.csv` | 36 | 36 targets and 360 error statistics |
| `table_s6.csv` | 7 | 7 targets and 70 error statistics |
| `table_s7.csv` | 43 | 430 region parameters |
| Total | 93 | 924 |

The population order, column mapping and all 924 numeric values match `Bkg_paper_Nov13_1.docx`. The four CSVs also match byte for byte between the repository and a clean temporary copy containing only the required code and tracked inputs. Each selector reproduced its CSV without touching the other outputs and ran in isolation with only its inputs and the standard library. Help and rejection of an invalid selector were verified. Temporary copies confirmed that a nonfinite current, a duplicate seed and an incomplete coarse grid each fail before replacing the affected CSV. Tracked data are unchanged. The CSVs are ignored by Git and verification scripts ran inline.

Stage 3A is complete.
