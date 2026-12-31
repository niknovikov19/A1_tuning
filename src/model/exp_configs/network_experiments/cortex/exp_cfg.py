"""Settings for the cortex experiment conditions."""

from ..apply_settings import apply_settings
from .presets import CONNS_EE, CORTEX_POPS, DURATION, PRESETS, T0_CALC


def apply_exp_cfg(cfg, run_key):
    """Apply a cortex condition to a fresh configuration. """
    preset = PRESETS[run_key]
    apply_settings(cfg, CORTEX_POPS, preset['conns_frozen'], DURATION, T0_CALC)

    # Enable connection labels and pointer broadcasting for E-E fading
    if preset['fader_on']:
        cfg.includeParamsLabel = True
        cfg.cache_efficient = 0
        cfg.subnet_params['conns_split'] = {f'{pre}, {post}': 0.5 for pre, post in CONNS_EE}
