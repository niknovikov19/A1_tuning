# A1 experiment code

## Inspect experiment settings

Run these commands from the repository root. They use the Python standard library and print one configuration as JSON to standard output. Every condition accepts seeds 1000 through 1014. See the [experiment configuration source map](exp_configs/README.md).

### Figure 3C ? Cortex

```sh
python -m src.model.run cortex exp_unconnected --seed 1000
python -m src.model.run cortex exp_connected --seed 1000
```

### Figure 4C ? Cortex

```sh
python -m src.model.run cortex exp_ee_surrogate --seed 1000
python -m src.model.run cortex exp_ee_fading --seed 1000
```

### Figure 5D ? Thalamus

```sh
python -m src.model.run thalamus exp_unconnected --seed 1000
python -m src.model.run thalamus exp_connected_220s --seed 1000
python -m src.model.run thalamus exp_feedback_correction --seed 1000
python -m src.model.run thalamus exp_static_correction --seed 1000
```

The JSON contains experiment overrides. `duration` and `t0_calc` give the end and start of the firing-rate measurement window in milliseconds. `subnet_params` lists active populations, projections selected for replacement or splitting, and the path to the target-rate CSV in the local checkout. `bkg_spike_inputs` gives the rate, weight, target section, noise and seed of each excitatory and inhibitory background spike source. `IClamp` gives constant currents in nA, and `ou_ctrl_params` gives the feedback settings when enabled.

`seed_main` takes the value of `--seed`. In [the batch settings](exp_configs/network_experiments/batch_params.py), `seeds.stim` equals `seed_main`, `seeds.conn` is twice that value, and `subnet_params.global_seed` is three times that value. Excitatory and inhibitory background seeds add 10000 and 20000 to the stimulus seed, respectively, plus the population's zero-based position in the background inputs. The builder adds the sum of the population name's character codes to the subnet seed for each frozen source. [Population targets](../../data/sim_params/target_state_1.csv) ? [Background input parameters](../../data/background_tuning/selected_input_rates/background_input_rates_by_population.csv)

## Follow the experiment assembly

Read `run_experiment(circuit, run_key, seed)` in [run.py](run.py). It shows where the preset, NetParams edits, surrogate construction, fader and controller enter the original sequence. The first missing operation is `create_base_cfg()`, which raises `NotImplementedError` when the function is called directly. The commands above use the separate settings entry point.

### Cortex ? IT2 ? IT3

The [cortex presets](exp_configs/network_experiments/cortex/presets.py) change the source of this excitatory input to IT3. The [local subnet builder](subnet_builder/README.md) applies the same rule selection to all configured projections. Its three-population toy example shows the transformation in Mermaid diagrams [before building](subnet_builder/test/demo/par.md) and [after building](subnet_builder/test/demo/par_sub.md).

| Condition | Treatment of IT2 ? IT3 |
| --- | --- |
| `exp_unconnected` | Replace the input with spikes from the frozen `IT2frz` source, as for the other inputs to active cells. |
| `exp_connected` | Keep the connection from active IT2 cells to IT3. |
| `exp_ee_surrogate` | Replace the input with spikes from `IT2frz`, as for the other cortical excitatory-to-excitatory pairs. |
| `exp_ee_fading` | Build both IT2 and `IT2frz` branches. Increase the recurrent multiplier from 0 to 1 while the surrogate multiplier falls from 1 to 0. |

In `exp_ee_fading`, `relabel_split_synapses` gives the two branches distinct receptor labels before cell instantiation. After network construction, `wire_fader` plays the recurrent schedule and its complement into two `SharedVar` mechanisms. Their shared signals feed the `pmod` pointer of the fast and NMDA receptors, which apply the branch multiplier to conductance. [Fader wiring](conn_fader.py) ? [SharedVar](mod/SharedVar.mod) ? [Fast receptor](mod/MyExp2SynBBModulated.mod) ? [NMDA receptor](mod/MyExp2SynNMDABBModulated.mod)

The 3?5 s ramp comes from `FADER_PTS` in the [cortex presets](exp_configs/network_experiments/cortex/presets.py), carried over from the current FADE source. The local builder copies the original rule weight to each branch. Saved configurations record a split value of 0.5 per pair. The exact historical builder revision and the resulting branch weights remain unknown. [Fade schedule provenance](../../dev_scratch/tuning_proc_cleanup/model_code.md#fig-4c-fade-schedule)

### Thalamus ? TC

All four [thalamus presets](exp_configs/network_experiments/thalamus/presets.py) give TC a resting 4 nA clamp and keep the separate excitatory and inhibitory background spike sources enabled. The factory declares the resting clamp, the second fixed clamp where configured, and the feedback actuator where enabled. [Preset application](exp_configs/network_experiments/thalamus/exp_cfg.py) ? [Clamp and actuator helpers](create_net_params.py)

| Condition | TC inputs and correction |
| --- | --- |
| `exp_unconnected` | Use surrogate connection inputs and the resting clamp for the 10 s run. |
| `exp_connected_220s` | Keep recurrent inputs among active populations and apply the resting clamp for 220 s. |
| `exp_feedback_correction` | Use the long recurrent setup and attach one controlled current per TC cell. The TC controller targets 8 Hz. |
| `exp_static_correction` | Use the long recurrent setup with two simultaneous TC clamps for 220 s. The second clamp adds the exported median of about ?0.23506 nA. |

For individual correction, the population controller receives all TC spikes with weight `1/N` and a 1 ms delay, with `N` equal to the global TC cell count. The controller output `z` is zero before 10 s, combines slow and fast feedback through 160 s, then holds the slow term throughout the 200?220 s rate window. The actuator uses zero baseline mean and zero noise amplitude. Its injected correction is `+0.005 * z` nA, where `z` is in Hz. The mechanism's outward-current variable `i` is `-0.005 * z` nA. [Pointer wiring](background_stim_new.py) ? [RateController2](mod/RateController2.mod) ? [NoiseIClampControlled2](mod/NoiseIClampControlled2.mod)

After simulation, `gather_ctrl_data` collects sampled `z` traces across ranks. The original A1 runner wrote them on the host to `<saveFolder>/<simLabel>_ctrl.pkl`. The correction export converts the last recorded `z` per population and seed to nA, then takes the population median across 15 seeds. The fixed-clamp preset reads the `I_median` entries. [Controller and trace collection](rate_ctrl.py) ? [Current correction export](../../data/thalamus/exp_feedback_correction/input_corrections.json)

## Full-model operations

The assembly in [run.py](run.py) marks the A1 operations still needed for simulation.

| Function | A1 operation |
| --- | --- |
| `create_base_cfg` | Create the base configuration with inherited receptor and simulation defaults. |
| `create_cell_and_pop_params` | Create NetParams with model dimensions, cell rules and populations. |
| `add_model_connections` | Populate the model's connection rules under its wiring flags. |
| `add_background_spikes` | Create the excitatory and inhibitory background NetStim sources and targets from the assigned settings. |
| `prepare_cell_metadata` | Capture cells, populations and GID metadata, and position cochlear cells when enabled. |
| `collect_cell_gids` | Collect per-population GID ranges after stimulus creation. |

Full simulation also requires NetPyNE, NEURON and the compiled NEURON mechanisms from A1, including the [mechanisms used by the fader and controller](mod/).
