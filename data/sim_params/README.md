# Shared inputs

These files specify parameters for background tuning and network experiments. The [grid and circuit table builders](../../src/data_preparation/README.md#rebuild-csv-files-from-raw-simulations) use `target_state_1.csv` to select populations. The circuit table builder also uses each population's target firing rate to calculate the signed error in Hz.

| Input | Role |
| --- | --- |
| `mech_changes_1.json` | Mechanism parameter changes |
| `target_sec_1.json` | Target sections for synaptic connections |
| `target_state_1.csv` | Target firing rates in Hz by population |
| `ibkg_mech1_verest_-70_thal_spkthr.json` | Baseline tonic currents in nA |
| `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json` | Background synaptic weights calibrated to a target postsynaptic potential |

See [fitted regions](../background_tuning/fine_scan_regions/) and [selected background rates](../background_tuning/selected_input_rates/) for the outputs of background tuning.
