# How the A1 tuning experiments work

The experiments examine how restoring recurrent connections affects population firing rates and whether feedback can bring thalamic populations closer to their target firing rates. This guide covers the isolated cortex (Figures 3C and 4C) and isolated thalamus (Figures 5D and 5E). See the [data guide](../../data/README.md#full-a1) for the combined thalamocortical experiments in Figure 6.

You can inspect the experiment settings and try the network transformation on a small example. The full A1 simulation requires [additional model components](#full-model-requirements). To reproduce the [figures](../paper_figures/README.md) or [tables](../paper_tables/README.md) from recorded data, you can skip the simulation entirely.

## Inspect an experiment

Run either command from the repository root with Python 3. Both use only the standard library and print the settings for one trial as JSON. Choose a seed from 1000 to 1014.

```sh
python -m src.model.run cortex exp_ee_fading --seed 1000
python -m src.model.run thalamus exp_feedback_correction --seed 1000
```

In [run.py](run.py), `build_settings` applies the selected [experiment preset](exp_configs/README.md) and derives the random seeds. The command stops here, before building any cells. To follow how the model uses these settings, read `run_experiment` in the same file.

| In the printed settings | What to look for |
| --- | --- |
| `subnet_params` | Active populations, projections with surrogate inputs (`conns_frozen`) and projections with both recurrent and surrogate branches (`conns_split`). |
| `bkg_spike_inputs` | Separate excitatory and inhibitory background spike sources for each population, with [rates chosen during background tuning](../../data/README.md#background-tuning). |
| `IClamp` and `ou_ctrl_params` | Constant currents in nA and, when feedback is enabled, the controller settings. |
| `t0_calc` and `duration` | Start and end of the firing-rate measurement window in milliseconds. |

## Cortex · Surrogate inputs and gradual restoration of recurrent input

All four [cortical conditions in Figures 3C and 4C](exp_configs/network_experiments/cortex/presets.py) use the same 36 cortical populations. They differ in which connections between these populations carry input from cortical neurons and which carry input from Poisson spike generators.

In Figure 3C, the two conditions differ across **all cortical projections**. Figure 4C isolates the contribution of **excitatory-to-excitatory (E–E) projections**. In both conditions in Figure 4C, connections involving inhibitory neurons remain recurrent.

| Panel | Experiment | E–E projections | Projections involving inhibitory neurons |
| --- | --- | --- | --- |
| 3C | `exp_unconnected` | Surrogate input | Surrogate input |
| 3C | `exp_connected` | Recurrent input | Recurrent input |
| 4C | `exp_ee_surrogate` | Surrogate input | Recurrent input |
| 4C | `exp_ee_fading` | Gradual transition from surrogate to recurrent input | Recurrent input |

### How the builder replaces inputs

Before NetPyNE creates cells, [`build_subnet`](run.py) passes the network's connection rules and the selected projections to [`SubnetParamBuilder2`](subnet_builder/subnet_par_builder_2.py). For each presynaptic population whose output needs replacing, the builder creates a corresponding surrogate population. Each unit is a Poisson spike generator (`NetStim`) set to the [target firing rate of the original population](../../data/sim_params/target_state_1.csv).

The builder changes the presynaptic source separately for each selected projection. A cortical population can therefore provide recurrent input to one group of neurons while its surrogate population provides input to another.

You can inspect a small network [before](subnet_builder/test/demo/par.md) and [after](subnet_builder/test/demo/par_sub.md) input replacement or [run the builder examples](subnet_builder/README.md) without NetPyNE or NEURON.

### How the fader restores recurrent E–E input in Figure 4C

In `exp_ee_fading`, the [cortical configuration](exp_configs/network_experiments/cortex/exp_cfg.py) selects all pairs of excitatory populations for splitting. For every E–E projection present in the model, the builder creates two branches with the same postsynaptic targets. One receives input from the original presynaptic neurons and the other from the corresponding surrogate population.

[`relabel_split_synapses`](conn_fader.py) assigns distinct synapse labels to the two branches. After NetPyNE creates the connections, [`wire_fader`](conn_fader.py) sends complementary conductance multipliers through [SharedVar](mod/SharedVar.mod) to the `pmod` pointer of each [fast](mod/MyExp2SynBBModulated.mod) and [NMDA](mod/MyExp2SynNMDABBModulated.mod) receptor.

All split projections follow the same schedule. From 3 to 5 s, the recurrent multiplier rises linearly from 0 to 1 while the surrogate multiplier falls from 1 to 0. The reported firing rates cover 7–10 s, when only the recurrent branch contributes.

<details>
<summary>Reading the connection labels in the code · IT2 → IT3</summary>

For the IT2 → IT3 projection, the two branches are `IT2 → IT3` and `IT2frz → IT3`. The suffix `frz` identifies the surrogate population. Each unit in `IT2frz` generates spikes at a mean rate of 2 Hz, the target for IT2. The same naming convention applies to every surrogate population.

</details>

<details>
<summary>What the saved Figure 4C settings establish</summary>

The saved configurations identify the split pairs and record 0.5 for each. The builder included here copies the original weight to both branches. The value 0.5 therefore does not halve either weight in this implementation. The 3–5 s transition follows `FADER_PTS` in the cortical presets and agrees with the paper. The saved configurations omit the schedule and builder version, so the exact historical implementation and branch weights remain unverified.

</details>

## Thalamus · Feedback and fixed input corrections

[Figure 5D](../paper_figures/README.md#figure-5) compares firing-rate errors in **seven thalamic populations**. Each population has its own [target firing rate](../../data/sim_params/target_state_1.csv) and [holding current](../../data/sim_params/ibkg_mech1_verest_-70_thal_spkthr.json). All four [experiments](exp_configs/network_experiments/thalamus/presets.py) include the holding current and excitatory and inhibitory background inputs.

The first two conditions compare firing rates under surrogate and recurrent input over different measurement windows. The other two test whether an additional current can reduce firing-rate errors in the recurrent network.

| Experiment | Inputs between thalamic populations | Additional current | Rate measurement |
| --- | --- | --- | --- |
| `exp_unconnected` | Surrogate | None | 7–10 s |
| `exp_connected_220s` | Recurrent | None | 200–220 s |
| `exp_feedback_correction` | Recurrent | Adjusted by feedback for each population in each trial | 200–220 s |
| `exp_static_correction` | Recurrent | Fixed at each population's median correction across 15 feedback trials | 200–220 s |

### How feedback sets the current for each population

All cells in a population receive the same correction. The controller uses the population's mean firing rate per cell to determine that correction.

1. **Estimate the firing rate.** [`make_rate_controller`](rate_ctrl.py) connects all neurons in the population to [RateController2](mod/RateController2.mod). Each spike contributes with a delay of 1 ms and a weight of `1/N`, where `N` is the population size. The controller computes the error as the target rate minus the estimated rate. The [firing-rate tables](../../data/README.md#circuit-firing-rates) report the opposite sign, measured rate minus target.
2. **Compute the correction.** The controller output `z` stays at zero for the first 10 s. From 10 to 160 s, a slow term accumulates persistent error and a fast term responds to short-term fluctuations. After 160 s only the slow term contributes, at its final value. The correction is therefore constant throughout the 200–220 s measurement window.
3. **Inject the current.** [`add_controlled_ou_stimuli`](create_net_params.py) defines a current source for each cell. [`add_noise_iclamp_ctrl`](background_stim_new.py) connects each source to its population's `z` signal. The [feedback preset](exp_configs/network_experiments/thalamus/exp_cfg.py) sets the baseline mean and noise amplitude to zero. [NoiseIClampControlled2](mod/NoiseIClampControlled2.mod) injects **0.005 nA per Hz of `z`**. Its outward-current variable `i` has the opposite sign.

### How the static condition uses the feedback trials

For each population, [Figure 5E](../paper_figures/README.md#figure-5) shows the final controller output `z` in Hz for each of 15 trials and the median across those trials. [Table S4](../paper_tables/README.md#table-s4) reports the median, mean and standard deviation of the corresponding currents in nA. Both use the [same trial data](../../data/thalamus/exp_feedback_correction/input_corrections.json).

The [static preset](exp_configs/network_experiments/thalamus/exp_cfg.py) reads the seven median currents from `I_median`. Each cell receives its population's median through a second clamp for the full 220 s. These values stay the same across trials.

<details>
<summary>Numerical example · Holding current and correction for TC</summary>

TC neurons have a target firing rate of 8 Hz. The median correction for this population is −0.23506 nA. Adding it to the 4 nA holding current gives approximately 3.765 nA per TC cell from the two clamps combined.

</details>

<details>
<summary>How the model assigns random seeds</summary>

The [batch settings](exp_configs/network_experiments/batch_params.py) use the requested seed for stimuli, twice that seed for connections and three times it for the subnet. Background sources add 10000 (excitatory) or 20000 (inhibitory) plus the population's zero-based position to the stimulus seed. For each surrogate source, `build_subnet` adds the sum of the character codes in the population name to the subnet seed.

</details>

<details>
<summary>How the model collects controller recordings</summary>

After simulation, [`gather_ctrl_data`](rate_ctrl.py) collects sampled controller traces across processes. The trial corrections use the last recorded `z` for each population. See the [controller trace guide](../paper_figures/controller_traces.md) for the recordings used in the supplementary figures.

</details>

## Full model requirements

[`run_experiment`](run.py) shows the order of operations. Calling it stops at `create_base_cfg` with `NotImplementedError`. A full simulation requires NetPyNE, NEURON, compiled A1 mechanisms including the [fader and controller mechanisms](mod/), and the six A1 operations listed below.

| Function | A1 operation |
| --- | --- |
| `create_base_cfg` | Create the base configuration with inherited receptor and simulation defaults. |
| `create_cell_and_pop_params` | Create NetParams with model dimensions, cell rules and populations. |
| `add_model_connections` | Populate the model's connection rules under its wiring flags. |
| `add_background_spikes` | Create the excitatory and inhibitory background NetStim sources and targets from the assigned settings. |
| `prepare_cell_metadata` | Capture cells, populations and GID metadata, and position cochlear cells when enabled. |
| `collect_cell_gids` | Collect per-population GID ranges after stimulus creation. |
