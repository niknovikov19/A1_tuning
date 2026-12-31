"""Settings for the thalamus experiment conditions."""

import json

from ..apply_settings import DIRPATH_REPO, apply_settings
from .presets import CTRL_PARAMS, PRESETS

FPATH_CORRECTIONS = DIRPATH_REPO / 'data' / 'thalamus' / 'exp_feedback_correction' / 'input_corrections.json'


def apply_exp_cfg(cfg, run_key):
    """Apply a thalamus condition to a fresh configuration. """
    preset = PRESETS[run_key]
    pops = preset['pops']
    apply_settings(cfg, pops, preset['conns_frozen'], preset['duration'], preset['t0_calc'])

    # The long CTRL runs explicitly set the duration of the resting clamps
    if preset['family'] == 'CTRL':
        for clamp in cfg.IClamp.values():
            clamp['dur'] = cfg.duration
        cfg.plot_ctrl_traces = 0

    # Set up feedback with zero baseline OU mean and standard deviation
    if preset['ctrl_on']:
        cfg.cache_efficient = 0
        cfg.add_ou_current = 1
        cfg.ou_common = 0
        cfg.ou_noise_duration = cfg.duration
        cfg.ou_tau = 10
        cfg.ou_pop_inputs = {pop: {'ou_mean': 0, 'ou_std': 0} for pop in pops}
        cfg.ou_ctrl_params = {**CTRL_PARAMS, 'target_rates': cfg.target_rates}

    # Apply the exported median as a separate constant current per population
    if preset['use_ibkg_ctrl']:
        with FPATH_CORRECTIONS.open(encoding='utf-8') as stream:
            I_median = json.load(stream)['I_median']
        for pop in pops:
            correction = {'amp': I_median[pop], 'dur': cfg.duration}
            cfg.IClamp[pop] = [cfg.IClamp[pop], correction]
