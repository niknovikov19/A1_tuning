# Shared inputs

The [experiment configurations](../../src/model/exp_configs/) share these five inputs. Both CSV builders use `target_state_1.csv` to select populations. The circuit table builder also uses its target rates to calculate signed rate errors.

| Input | Role |
| --- | --- |
| `mech_changes_1.json` | Mechanism parameter changes |
| `target_sec_1.json` | Target sections for synaptic connections |
| `target_state_1.csv` | Target firing rates by population |
| `ibkg_mech1_verest_-70_thal_spkthr.json` | Baseline tonic currents |
| `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json` | Background synaptic weights calibrated to a target PSP |

See [fitted regions](../background_tuning/fine_scan_regions/) and [selected background rates](../background_tuning/selected_input_rates/) for the outputs of background tuning.
