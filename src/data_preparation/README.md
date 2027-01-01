# Prepare firing-rate data for the paper

The study uses firing rates to answer two questions.

- **Background tuning (Fig. 2B–C).** Which rates of excitatory and inhibitory background input bring each neuronal population to its target firing rate?
- **Circuit experiments (Fig. 2E and Figs. 3–6).** How far does each population's measured firing rate deviate from that target under different experimental conditions?

The repository includes the [target firing rate for each population](../../data/sim_params/target_state_1.csv) in Hz and the data needed to reproduce the [figures](../paper_figures/README.md) and [tables](../paper_tables/README.md). Use the commands below to check how the firing-rate data were processed. Run them from the repository root.

| What you can reproduce | Additional files needed | Python dependencies |
| --- | --- | --- |
| [Choice of background inputs for each population](#choose-background-inputs-for-each-population) | None | NumPy, SciPy, Matplotlib |
| [Population responses to different background inputs](#rebuild-the-background-scan-grids) | Raw background scan results and configurations | Standard library |
| [Firing rates and errors for each trial](#rebuild-the-circuit-firing-rate-tables) | Raw circuit results and configurations | Standard library |

## Choose background inputs for each population

For each of the 43 populations, the simulations varied the excitatory input rate (`rxe`) and the inhibitory input rate (`rxi`). A **firing-rate grid** records the population's measured firing rate at each tested pair of input rates. Figures 2B and 2C illustrate the two scans for IT5A, whose target firing rate is 5 Hz.

The [selection script](fit_regions_and_select_rates.py) uses two grids included in `data/background_tuning/`.

1. **Coarse scan (Fig. 2B).** The [coarse grid](../../data/background_tuning/firing_rate_grids/coarse_scan.csv) covers a broad range of input pairs. For each population, the script estimates the region of this two-dimensional space that the fine scan explored. It reads the fitting parameters from the `params` block of each [scan group file](../../data/background_tuning/fine_scan_regions/) and recomputes the region boundaries.
2. **Fine scan (Fig. 2C).** The [fine grid](../../data/background_tuning/firing_rate_grids/fine_scan.csv) samples that region more densely. The script smooths the measured firing rates and traces the contour where the response equals the population's target. It selects the middle point in the ordered list of contour vertices and converts it to a pair of input rates.

Install the [quick-start packages](../../README.md#quick-start), then run the calculation for all populations.

```sh
python -m src.data_preparation.fit_regions_and_select_rates
```

| Output under `demo_outputs/data/background_tuning/` | Contents |
| --- | --- |
| `fine_scan_regions/regions_<group>.json` | Fine-scan boundaries for each population, grouped into 13 files |
| `selected_input_rates/selected_rates.csv` | One row per population with its scan group, target firing rate and two selected input rates in Hz |

**Check the IT5A row.** For `target_rate = 5` Hz, the selected excitatory and inhibitory input rates are `rxe = 8705` Hz and `rxi = 2081` Hz. See the [Fig. 2C notes](../exploration/background_tuning.md#reproduce-the-panels-and-tables) for the difference between the contour used to select these inputs and the one visible in the manuscript.

To compare selections with the [inputs used in the simulations](../../data/background_tuning/selected_input_rates/background_input_rates_by_population.csv), match `pop_name` to `pop`. The target firing rate appears as `target_rate` in the generated CSV and `r0` in the simulation inputs. Both files use `rxe` and `rxi` for the two input rates.

## Rebuild CSV files from raw simulations

The next two commands require the [full set of raw simulation files](../../data/sim_outputs_raw/README.md#directory-layout-for-the-full-dataset). The repository includes [one configuration and result pair](../../data/sim_outputs_raw/README.md#cortical-firing-rates-in-figures-2d-and-2e) from the isolated cortex. Each simulation has a configuration (`cfg/cfg_<suffix>.json`) and a result (`results/result_<suffix>.json`) with the same suffix. Both scripts keep measurements for populations listed in the target firing-rate file.

Place the files under `data/sim_outputs_raw/` as described below. To use another location, pass `--sim-outputs PATH` to either command, where `PATH` points to the directory containing the circuit or `background_tuning/` folders.

### Rebuild the background scan grids

The [grid builder](build_rate_grids.py) combines measurements from all scan groups. Place each group's file pairs in `background_tuning/<scan>/<group>/` under the raw data directory. Use `coarse_scan` or `fine_scan` for `<scan>`.

```sh
python -m src.data_preparation.build_rate_grids
```

The script writes `coarse_scan.csv` and `fine_scan.csv` to `demo_outputs/data/background_tuning/firing_rate_grids/`. To select background inputs using these new grids, run

```sh
python -m src.data_preparation.fit_regions_and_select_rates --grid-dir demo_outputs/data/background_tuning/firing_rate_grids
```

### Rebuild the circuit firing-rate tables

The [table builder](build_rate_tables.py) combines trials from the isolated cortex, isolated thalamus and full A1 model. Place each experiment's file pairs in `<circuit>/<experiment>/` under the raw data directory. The circuit folders are `cortex/`, `thalamus/` and `full_a1/`.

```sh
python -m src.data_preparation.build_rate_tables
```

The script writes one [firing-rate table](../../data/README.md#circuit-firing-rates) per circuit to `demo_outputs/data/<circuit>/firing_rates.csv`. Each row identifies an experiment, a population and a trial seed. The firing-rate error is the measured rate minus the target rate, in Hz.

## Compare separate runs

By default, the scripts write to `demo_outputs/data/`. To keep two runs side by side, pass `--output-root PATH` with a different directory for each run. This is useful when comparing selections from the original and rebuilt grids. Use `--output-root data` only if you intend to replace the reference files.
