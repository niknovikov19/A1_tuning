# Reference data

A clean checkout includes the three [circuit rate tables](rate_tables/) and the two [combined scan grids](background_tuning/rate_grids/).

| CSV | Rows |
| --- | ---: |
| [Cortex](rate_tables/cortex.csv) | 2,664 |
| [Thalamus](rate_tables/thalamus.csv) | 1,050 |
| [Full A1](rate_tables/full_a1.csv) | 4,644 |
| [Coarse scan](background_tuning/rate_grids/coarse_scan.csv) | 177,600 |
| [Fine scan](background_tuning/rate_grids/fine_scan.csv) | 157,690 |

Each scan row records a rate in Hz. The coarse grid's `rxe` and `rxi` coordinates are in kHz. The fine grid's `drxe_pos` and `rxi_pos` are integer positions. A zero is a recorded zero rate. The value `nan` marks a rate recorded as undefined in the source JSON (33 coarse rows and 25 fine rows). Population-point combinations absent from the source have no row.

[Shared simulation inputs](../inputs/) and the [thalamic controller correction export](current_corrections/ibkg_ctrl_1.json) are also checked in. The older coarse and fine CSVs under [background_tuning/](background_tuning/) are comparison subsets. Generated demo files belong in the ignored `demo_outputs/` directory at the repository root.

## Regenerate the CSVs

The release archive should contain the complete `data/sim_outputs/` tree. The Zenodo URL is pending publication. The [transfer inventory](../dev_scratch/tuning_proc_cleanup/hpc_data_transfer.md) records the 10,318 job pairs and how the full dataset was assembled from the HPC transfer archive and earlier local results.

For a local reproduction check, make an archive from the complete source tree, then copy that archive into the clean checkout's `data/_temp/` directory. Run the first command from the repository containing the complete source tree.

```sh
tar -cf data/_temp/a1_tuning_assembled_data.tar data/sim_outputs
```

Run the remaining commands from the clean checkout's repository root. Both builders use the standard library. The `-S` flag disables Python's site initialization for the check.

```sh
tar -xf data/_temp/a1_tuning_assembled_data.tar
python -B -S -m analysis.build_rate_tables --output-root data/_temp/rebuilt
python -B -S -m analysis.background_tuning.build_rate_grids --output-root data/_temp/rebuilt
```

The default output root is `data/`. Use `--sim-outputs PATH` to read a different extracted tree. The source JSONs, archive, and comparison outputs are ignored by Git.

## Verification

Python 3.8.10 regenerated all five CSVs from an unpacked copy of the complete dataset. Comparing parsed CSVs found identical headers, row order, and values. The IT5 and thalamic relay coarse subsets and the IT5A fine subset matched the historical rate and coordinate values after accounting for coarse coordinate units. The [build brief](../dev_scratch/tuning_proc_cleanup/rate_tables_and_grids.md) records the schemas and source fields.
