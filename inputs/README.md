# Shared inputs

These three shared inputs belong in Git. The circuit table builder uses `target_state_1.csv` to calculate signed rate errors.

| Input | Role |
| --- | --- |
| `target_state_1.csv` | Target firing rates by population |
| `ibkg_mech1_verest_-70_thal_spkthr.json` | Baseline tonic currents |
| `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json` | Background synaptic weights calibrated to a target PSP |

Shared model specifications are in [`exp_configs/common/`](../exp_configs/common/). See [fitted regions](../data/background_tuning/fit_regions/) and [selected background rates](../data/background_tuning/select_rates/) for the outputs of background tuning.
