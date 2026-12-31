# Prepare reference datasets

Run the commands from the repository root, the directory containing `README.md`, `src/` and `data/`. Use the Python version in the [quick start](../../README.md#quick-start). The two JSON-to-CSV builders use the standard library. Install the quick-start packages to run region fitting and rate selection.

| Module | Required inputs | Dependencies | Command | Default output |
| --- | --- | --- | --- | --- |
| [`build_rate_tables`](build_rate_tables.py) | Paired circuit JSONs in `data/sim_outputs_raw/{cortex,thalamus,full_a1}/<experiment>/` and [targets](../../data/sim_params/target_state_1.csv) | Python standard library | `python -m src.data_preparation.build_rate_tables` | `demo_outputs/data/{cortex,thalamus,full_a1}/firing_rates.csv` |
| [`build_rate_grids`](build_rate_grids.py) | Paired scan JSONs in `data/sim_outputs_raw/background_tuning/{coarse_scan,fine_scan}/<group>/` and [targets](../../data/sim_params/target_state_1.csv) | Python standard library | `python -m src.data_preparation.build_rate_grids` | `demo_outputs/data/background_tuning/firing_rate_grids/`, containing `coarse_scan.csv` and `fine_scan.csv` |
| [`fit_regions_and_select_rates`](fit_regions_and_select_rates.py) | [Coarse and fine grid CSVs](../../data/background_tuning/firing_rate_grids/), [saved group fit settings](../../data/background_tuning/fine_scan_regions/) and [targets](../../data/sim_params/target_state_1.csv) | NumPy, SciPy, Matplotlib | `python -m src.data_preparation.fit_regions_and_select_rates` | `demo_outputs/data/background_tuning/fine_scan_regions/regions_<group>.json` and `demo_outputs/data/background_tuning/selected_input_rates/selected_rates.csv` |

## Build CSVs from raw JSONs

Place the matched `cfg/cfg_<suffix>.json` and `results/result_<suffix>.json` files in each experiment or scan-group directory. The [data guide](../../data/README.md#optional-raw-simulation-jsons) describes that layout. Keep the `cortex/`, `thalamus/`, `full_a1/` and `background_tuning/` subdirectories directly under `data/sim_outputs_raw/`. If the extracted tree lives elsewhere, pass `--sim-outputs PATH` to either builder, with `PATH` pointing to the directory containing those subdirectories.

```sh
python -m src.data_preparation.build_rate_tables
python -m src.data_preparation.build_rate_grids
```

Compare the generated CSVs under `demo_outputs/data/` with the files at the same relative paths under `data/`. For example, compare `demo_outputs/data/cortex/firing_rates.csv` with `data/cortex/firing_rates.csv`.

## Fit regions and select rates

Use the included grid CSVs to fit the regions and select the inputs. This command works from a checkout with the quick-start dependencies installed.

```sh
python -m src.data_preparation.fit_regions_and_select_rates
```

After running `build_rate_grids` on the paired scan JSONs, run the same calculation with the newly generated CSVs.

```sh
python -m src.data_preparation.fit_regions_and_select_rates --grid-dir demo_outputs/data/background_tuning/firing_rate_grids
```

Both commands use the saved group settings and population targets under `data/`. They write 13 fitted region JSONs and a CSV with the columns `group,pop_name,target_rate,rxe,rxi`. The target and input rates are in Hz. See the [background-tuning guide](../exploration/background_tuning.md) for the corresponding rate maps.

All three modules accept `--output-root PATH` if you need to keep successive results in different directories. Reserve `--output-root data` for deliberate updates to the reference file tree.
