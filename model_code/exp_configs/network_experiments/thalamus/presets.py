"""Condition settings for the FADE and CTRL experiments in Fig. 5D."""

FADE_POPS = ('TC', 'HTC', 'TCM', 'TI', 'TIM', 'IRE', 'IREM')
CTRL_POPS = ('TC', 'HTC', 'TI', 'IRE', 'TCM', 'TIM', 'IREM')

# Keep the source orders for population-dependent background seeds
FADE_SETTINGS = {
    'family': 'FADE', 'exp_label': 'thal_unconn',
    'pops': FADE_POPS, 'conns_frozen': 'all',
    'duration': 10000, 't0_calc': 7000,
}
CTRL_SETTINGS = {
    'family': 'CTRL', 'exp_label': 'thal',
    'pops': CTRL_POPS, 'conns_frozen': (),
    'duration': 220000, 't0_calc': 200000,
}

# ctrl_on enables feedback and use_ibkg_ctrl adds the exported median current
PRESETS = {
    'unconnected': {
        **FADE_SETTINGS, 'ctrl_on': False, 'use_ibkg_ctrl': False,
    },
    'recurrent_long': {
        **CTRL_SETTINGS, 'ctrl_on': False, 'use_ibkg_ctrl': False,
    },
    'individual_correction': {
        **CTRL_SETTINGS, 'ctrl_on': True, 'use_ibkg_ctrl': False,
    },
    'median_correction': {
        **CTRL_SETTINGS, 'ctrl_on': False, 'use_ibkg_ctrl': True,
    },
}

CTRL_PARAMS = {
    'controller_mod': 'RateController2',
    't0': 10000,
    'tlock': 160000,
    'tau_rate_ctrl': 100,
    'taum_ctrl': 2500,
    'tauu_ctrl': 100,
    'ks_ctrl': 1e-4,
    'ku_ctrl': 1e-3,
    'epsm_ctrl': 0.1,
    'z0': 0,
    'mu_gain': 0.005,
    'sigma_gain': 0,
}
