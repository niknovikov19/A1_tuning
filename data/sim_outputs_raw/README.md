# Raw simulation outputs

This repository includes the configuration and results of one isolated cortex simulation. The full dataset is too large for Git and is planned for release on Zenodo.

The full dataset is needed to rebuild the firing-rate tables and grids from individual simulations. All data needed to reproduce the paper's figures and tables are already in the repository.

## Cortical firing rates in Figures 2D and 2E

In the included simulation (`exp_unconnected_6s_10s`, seed 1000), all cortical projections use surrogate inputs. Figure 2D shows how the firing rate of population IT5A varies over time. Its mean over the final four seconds (6–10 s) is **4.92 Hz**, one of the observations in Figure 2E.

| File | Contents |
| --- | --- |
| [`cfg_00000_seed_1000.json`](example/cfg_00000_seed_1000.json) | Measurement window in ms, from `simConfig.t0_calc` to `simConfig.duration`. |
| [`result_00000_seed_1000.json`](example/result_00000_seed_1000.json) | Measurement window in seconds (`t_limits_r`) and mean firing rate in Hz (`rates.IT5A`). |
| [`firing_rates.csv`](../cortex/firing_rates.csv) | The same mean in the `rate` column for `exp_unconnected_6s_10s`, seed `1000`, population `IT5A`. |

## Directory layout for the full dataset

The [data preparation scripts](../../src/data_preparation/README.md) expect the following directories under `data/sim_outputs_raw/` by default.

```text
sim_outputs_raw/
|-- background_tuning/
|-- cortex/
|-- thalamus/
`-- full_a1/
```

Each circuit directory contains one folder per experiment. In `background_tuning/`, the `coarse_scan/` and `fine_scan/` directories contain one folder per scan group.

Within each experiment or scan group, the configuration and result for a simulation share the same filename suffix.

```text
cortex/exp_unconnected_6s_10s/
|-- cfg/cfg_00000_seed_1000.json
`-- results/result_00000_seed_1000.json
```
