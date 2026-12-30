# Reproduce supplementary Tables S4–S7

Run the commands from the repository root with Python 3.8 or newer. The examples use the standard library and the files tracked under `data/`.

```sh
python -m examples.tables.build_tables
python -m examples.tables.build_tables s4
python -m examples.tables.build_tables s5
python -m examples.tables.build_tables s6
python -m examples.tables.build_tables s7
```

The first command generates all four tables. Pass a table name to generate its CSV alone or use `--help` for the command syntax. Each run prints the paths it writes. Rerunning a command replaces the corresponding files under `demo_outputs/tables/`.

| Table | Output under `demo_outputs/tables/` | Population rows | Tracked inputs |
| --- | --- | ---: | --- |
| S4 | `table_s4.csv` | 7 | [Current correction export](../../data/current_corrections/ibkg_ctrl_1.json) |
| S5 | `table_s5.csv` | 36 | [Cortex](../../data/rate_tables/cortex.csv) and [full A1](../../data/rate_tables/full_a1.csv) rate tables |
| S6 | `table_s6.csv` | 7 | [Thalamus](../../data/rate_tables/thalamus.csv) and [full A1](../../data/rate_tables/full_a1.csv) rate tables |
| S7 | `table_s7.csv` | 43 | [Coarse scan](../../data/background_tuning/rate_grids/coarse_scan.csv) and [13 saved region files](../../data/background_tuning/fit_regions/) |

Each CSV has a single header and one row per population, in manuscript order. The population column is `pop_name`.

## Table S4

The manuscript's median, mean and standard deviation columns correspond to `median_nA`, `mean_nA` and `sd_nA`. The script reads the 15 current corrections per population from `I_per_job` in nA. It checks the median against `I_median` and uses population standard deviation with divisor 15. The output shows four decimal places.

## Tables S5 and S6

`target_rate_hz` is the manuscript's target rate. Each error column in the manuscript is a pair of numbers printed as mean ± SD. In the CSV, each condition has two adjacent numeric columns, `<prefix>_mean_error_hz` and `<prefix>_sd_error_hz`.

| Table | Manuscript condition | Prefix | Rate CSV | Run | Window (s) |
| --- | --- | --- | --- | --- | --- |
| S5 | Isolated cortex, Original | `original` | `cortex.csv` | `recurrent` | 7–10 |
| S5 | Isolated cortex, All-surr. | `all_surr` | `cortex.csv` | `unconnected` | 7–10 |
| S5 | Isolated cortex, E-E surr. | `ee_surr` | `cortex.csv` | `ee_surrogate` | 7–10 |
| S5 | Isolated cortex, E-E faded | `ee_faded` | `cortex.csv` | `ee_fading` | 7–10 |
| S6 | Isolated thalamus, Original | `original` | `thalamus.csv` | `recurrent_long` | 200–220 |
| S6 | Isolated thalamus, All-surr. | `all_surr` | `thalamus.csv` | `unconnected` | 7–10 |
| S6 | Isolated thalamus, Corr. trial | `corr_trial` | `thalamus.csv` | `individual_correction` | 200–220 |
| S6 | Isolated thalamus, Corr. median | `corr_median` | `thalamus.csv` | `median_correction` | 200–220 |
| S5 and S6 | Thalamocortical, E-E faded (S5) or Corr. median (S6) | `full_a1` | `full_a1.csv` | `ee_fading_corrected/20s_15seeds` | 15–20 |

For each population and condition, the script uses the 15 signed errors in Hz, computed as rate minus target, from seeds 1000–1014. It checks the time bounds and target consistency before calculating the arithmetic mean and sample standard deviation with divisor 14. The statistics are written to two decimal places.

## Table S7

| Manuscript quantity | CSV columns | Source and units |
| --- | --- | --- |
| Maximum excitatory and inhibitory rates | `rxe_max_khz`, `rxi_max_khz` | Independent coordinate maxima from the population's coarse scan, in kHz |
| Region origin | `rxe_c_khz`, `rxi_c_khz` | Saved `rxe0` and `rxi0`, converted from Hz to kHz |
| Region dimensions | `drxe_khz`, `drxi_khz` | Saved `drxe` and `drxi`, converted from Hz to kHz |
| Region slope | `slope` | Saved `rxi_rxe_slope`, dimensionless, three decimal places |
| High firing-rate level | `r_high_hz` | Saved `params.r_levels[1]` in Hz, using the saved population order for group lists |
| Region margins | `alpha`, `beta` | First and second entries of `params.r_margins`, dimensionless |

The coarse-scan group identifies the saved region file. Within each group the script joins the coarse observations to the fit by population name.
