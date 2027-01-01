# Experiment configurations

The settings command covers eight conditions in the isolated cortex and isolated thalamus. Each preset specifies the experiment settings shared across trials. The seed selects one trial within that condition.

## Match an experiment to the data

Choose the circuit and experiment ID together. In the linked firing-rate table, filter the `run` column by that ID and the `seed` column by trial. The same ID can occur in several circuits.

| Paper panel | Circuit and firing-rate table | Experiment IDs accepted by the command | Rate window |
| --- | --- | --- | --- |
| 3C | [`cortex`](../../../data/cortex/firing_rates.csv) | `exp_unconnected`, `exp_connected` | 7–10 s |
| 4C | [`cortex`](../../../data/cortex/firing_rates.csv) | `exp_ee_surrogate`, `exp_ee_fading` | 7–10 s |
| 5D | [`thalamus`](../../../data/thalamus/firing_rates.csv) | `exp_unconnected` | 7–10 s |
| 5D | [`thalamus`](../../../data/thalamus/firing_rates.csv) | `exp_connected_220s`, `exp_feedback_correction`, `exp_static_correction` | 200–220 s |

The [data guide](../../../data/README.md#circuit-firing-rates) also lists experiments outside this command's scope. In particular, Figures 2D–E use `cortex/exp_unconnected_6s_10s`, with a different measurement window from Figure 3C.

## Inspect one trial

Run this example from the repository root with Python 3. The command uses the standard library and prints JSON to the terminal.

```sh
python -m src.model.run thalamus exp_feedback_correction --seed 1000
```

Substitute any circuit and experiment ID from the same row above. Each condition accepts seeds 1000–1014. The output contains the settings applied by the preset. For this example, `t0_calc = 200000` and `duration = 220000` give the rate window in milliseconds. The corresponding rows in the [thalamus table](../../../data/thalamus/firing_rates.csv) give the same interval in seconds. The feedback settings in `ou_ctrl_params` include the target firing rates and the times when feedback starts and locks.

The [model guide](../README.md#inspect-an-experiment) explains the remaining fields and how the model uses them. The command stops after printing the settings, even when the simulation flag `need_run` is set.

## Where the settings come from

- The [cortex presets](network_experiments/cortex/presets.py) and [thalamus presets](network_experiments/thalamus/presets.py) specify active populations, connection changes and timing.
- [Shared settings](network_experiments/apply_settings.py) load the [simulation inputs](../../../data/sim_params/README.md) and [background input rates and weights](../../../data/background_tuning/selected_input_rates/background_input_rates_by_population.csv). The [batch settings](network_experiments/batch_params.py) derive random seeds for each trial.
- The [static correction condition](network_experiments/thalamus/exp_cfg.py) also reads the [median currents from the feedback trials](../../../data/thalamus/exp_feedback_correction/input_corrections.json).

The [coarse scan](background_tuning/coarse_scan/), [fine scan](background_tuning/fine_scan/) and [full A1](network_experiments/full_a1/) folders contain draft simulation code that depends on the original model environment. To work with their recorded results, see [background tuning](../../../data/README.md#background-tuning) and [full A1 data](../../../data/README.md#full-a1).
