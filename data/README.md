# Reference data

| Directory | Contents |
| --- | --- |
| `sim_outputs/` | Per-job configuration and result JSONs. Arranged by circuit and run or by background scan stage and group. |
| [rate_tables/](rate_tables/) | Planned circuit firing-rate comparison CSVs |
| [background_tuning/](background_tuning/) | Scan summaries, fitted regions and selected background rates |
| [current_corrections/](current_corrections/) | Controller export `ibkg_ctrl_1.json` from the thalamic individual-correction runs |

Shared inputs are in [inputs/](../inputs/). Generated demo files belong in `demo_outputs/` at the repository root.

## Reference CSVs and their JSON inputs

The [implementation plan](../dev_scratch/tuning_proc_cleanup/rate_tables_and_grids.md) specifies three circuit CSVs and two combined background scan CSVs. A checkout will supply these reference CSVs. To regenerate them, save the release archive under `data/_temp/` and extract it from the repository root so the job files land under `data/sim_outputs/`, then run the two Python commands specified in the plan. Add the versioned Zenodo link here when the full dataset is published.

The local working tree already contains the complete JSON inputs. The HPC transfer archive in `data/_temp/` supplied new files that were merged with earlier local results. See the [source inventory and completed transfer](../dev_scratch/tuning_proc_cleanup/hpc_data_transfer.md). Both local JSON directories are ignored by Git.

The existing `background_tuning/coarse_scan/` and `background_tuning/fine_scan/` CSVs are comparison subsets for the initial build. The two combined grids will go under `background_tuning/rate_grids/`.
