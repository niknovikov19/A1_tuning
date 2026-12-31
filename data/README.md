# Reference data

**[REPOSITORY RULE](../README.md) - Keep references in `data/`. Write generated results to `demo_outputs/` by default.**

A clean checkout includes the three circuit firing-rate tables below and the two [combined scan grids](background_tuning/firing_rate_grids/).

| CSV | Rows |
| --- | ---: |
| [Cortex](cortex/firing_rates.csv) | 2,664 |
| [Thalamus](thalamus/firing_rates.csv) | 1,050 |
| [Full A1](full_a1/firing_rates.csv) | 4,644 |
| [Coarse scan](background_tuning/firing_rate_grids/coarse_scan.csv) | 17,200 |
| [Fine scan](background_tuning/firing_rate_grids/fine_scan.csv) | 14,289 |

Each scan row records a rate in Hz. The coarse grid's `rxe` and `rxi` coordinates are in kHz. The fine grid's `drxe_pos` and `rxi_pos` are integer positions. A zero is a recorded zero rate. Both grids and circuit tables include only populations listed in [the target file](sim_params/target_state_1.csv). This excludes frozen surrogate inputs. Population-point combinations absent from the source have no row.

[Shared simulation inputs](sim_params/) and the [thalamic controller correction export](thalamus/exp_feedback_correction/input_corrections.json) are also checked in. The [fitted regions](background_tuning/fine_scan_regions/) define the fine scan. The [selected rates](background_tuning/selected_input_rates/) supply background inputs to circuit simulations.

## Regenerate the CSVs

The release archive should contain the complete `data/sim_outputs_raw/` tree. The Zenodo URL is pending publication. The [transfer inventory](../dev_scratch/tuning_proc_cleanup/finished/hpc_data_transfer.md) records the 10,318 job pairs and how the full dataset was assembled from the HPC transfer archive and earlier local results.

If the complete JSON tree is already in `data/sim_outputs_raw/`, run the two commands below from the repository root. Both builders use only the Python standard library.

```sh
python -m src.analysis.build_rate_tables
python -m src.analysis.background_tuning.build_rate_grids
```

Compare the generated files under `demo_outputs/data/` with the same relative paths under `data/`. Git ignores the generated copies.

Use `--sim-outputs PATH` for a different extracted JSON tree or `--output-root PATH` for a different destination. **Maintainers only use `--output-root data` to deliberately replace the reference CSVs.**

### Prepare a clean checkout before publication

From the repository containing the complete source tree, create the archive.

```sh
tar -cf data/_temp/a1_tuning_assembled_data.tar data/sim_outputs_raw
```

Create `data/_temp/` in the clean checkout and copy the archive there. From the checkout root, extract it and then run the two builders above.

```sh
tar -xf data/_temp/a1_tuning_assembled_data.tar
```

## Verification

Python 3.8.10 regenerated all five CSVs from an unpacked copy of the complete dataset. Comparing parsed CSVs found identical headers, row order, and values. The IT5 and thalamic relay coarse subsets and the IT5A fine subset matched the historical rate and coordinate values after accounting for coarse coordinate units. The [build brief](../dev_scratch/tuning_proc_cleanup/finished/rate_tables_and_grids.md) records the schemas and source fields.
