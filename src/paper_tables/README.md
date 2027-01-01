# Reproduce supplementary Tables S4–S7

Run the [table builder](build_tables.py) from the repository root with Python 3.8 or newer. It uses the standard library and the supplied files under `data/`.

```sh
python -m src.paper_tables.build_tables
python -m src.paper_tables.build_tables s4
```

The first command generates all four tables. The second generates Table S4 alone. To generate a different table, replace `s4` with its selector from the index. Each command prints the paths it writes. Rerunning a command replaces the corresponding files under `demo_outputs/paper_tables/`.

| Publication table | Quantities reported | Supplied inputs | Selector | CSV filename | Population rows |
| --- | --- | --- | --- | --- | ---: |
| Table S4 | Median, mean and standard deviation of learned thalamic input currents | [Input corrections](../../data/thalamus/exp_feedback_correction/input_corrections.json) | `s4` | `table_s4.csv` | 7 |
| Table S5 | Cortical firing-rate targets and mean ± SD of signed errors in isolated cortex and full A1 | [Cortex rates](../../data/cortex/firing_rates.csv), [full A1 rates](../../data/full_a1/firing_rates.csv) | `s5` | `table_s5.csv` | 36 |
| Table S6 | Thalamic firing-rate targets and mean ± SD of signed errors in isolated thalamus and full A1 | [Thalamus rates](../../data/thalamus/firing_rates.csv), [full A1 rates](../../data/full_a1/firing_rates.csv) | `s6` | `table_s6.csv` | 7 |
| Table S7 | Coarse scan maxima and fitted fine-scan region parameters | [Coarse grid](../../data/background_tuning/firing_rate_grids/coarse_scan.csv), [13 saved region files](../../data/background_tuning/fine_scan_regions/) | `s7` | `table_s7.csv` | 43 |

Each CSV has a single header and one row per population, in manuscript order. The population column is `pop_name`.

## Table S4

The manuscript's median, mean and standard deviation columns correspond to `median_nA`, `mean_nA` and `sd_nA`. The script reads the 15 current corrections per population from `I_per_job` in nA. It checks the median against `I_median` and uses population standard deviation with divisor 15. The output shows four decimal places.

## Tables S5 and S6

`target_rate_hz` is the target firing rate for the population. Each error column in the manuscript is a pair of numbers printed as mean ± SD. In the CSV, each condition has two adjacent numeric columns, `<prefix>_mean_error_hz` and `<prefix>_sd_error_hz`.

| Table | Manuscript condition | Prefix | Rate CSV | Run | Window (s) |
| --- | --- | --- | --- | --- | --- |
| S5 | Isolated cortex, Original | `original` | `cortex/firing_rates.csv` | `exp_connected` | 7–10 |
| S5 | Isolated cortex, All-surr. | `all_surr` | `cortex/firing_rates.csv` | `exp_unconnected` | 7–10 |
| S5 | Isolated cortex, E-E surr. | `ee_surr` | `cortex/firing_rates.csv` | `exp_ee_surrogate` | 7–10 |
| S5 | Isolated cortex, E-E faded | `ee_faded` | `cortex/firing_rates.csv` | `exp_ee_fading` | 7–10 |
| S6 | Isolated thalamus, Original | `original` | `thalamus/firing_rates.csv` | `exp_connected_220s` | 200–220 |
| S6 | Isolated thalamus, All-surr. | `all_surr` | `thalamus/firing_rates.csv` | `exp_unconnected` | 7–10 |
| S6 | Isolated thalamus, Corr. trial | `corr_trial` | `thalamus/firing_rates.csv` | `exp_feedback_correction` | 200–220 |
| S6 | Isolated thalamus, Corr. median | `corr_median` | `thalamus/firing_rates.csv` | `exp_static_correction` | 200–220 |
| S5 and S6 | Thalamocortical, E-E faded (S5) or Corr. median (S6) | `full_a1` | `full_a1/firing_rates.csv` | `exp_ee_fading_corrected_20s_15seeds` | 15–20 |

For each population and condition, the script uses the 15 signed errors in Hz, computed as rate minus target, from seeds 1000–1014. It checks the time bounds and target consistency before calculating the arithmetic mean and sample standard deviation with divisor 14. The statistics are written to two decimal places.

## Table S7

| Manuscript quantity | CSV columns | Source and units |
| --- | --- | --- |
| Maximum excitatory and inhibitory background input rates | `rxe_max_khz`, `rxi_max_khz` | Independent coordinate maxima from the population's coarse scan, in kHz |
| Region origin | `rxe_c_khz`, `rxi_c_khz` | Saved `rxe0` and `rxi0`, converted from Hz to kHz |
| Region dimensions | `drxe_khz`, `drxi_khz` | Saved `drxe` and `drxi`, converted from Hz to kHz |
| Region slope | `slope` | Saved `rxi_rxe_slope`, dimensionless, three decimal places |
| High firing-rate level | `r_high_hz` | Saved `params.r_levels[1]` in Hz, using the saved population order for group lists |
| Region margins | `alpha`, `beta` | First and second entries of `params.r_margins`, dimensionless |

The coarse-scan group identifies the saved region file. Within each group the script joins the coarse observations to the fit by population name.
