"""Locate archived A1 background tuning inputs by stage and population group."""

from pathlib import Path


_LOCAL_RESULTS = Path(__file__).resolve().parents[2] / 'exp_results'
_SCANS = Path('batch_rxbkg_unconn_state1_mech1')
_GRID = '2d_20x20_psp_0.5_xsec_soma_soma'
_COARSE = _SCANS / 'pops_inpsur_newsec_var_rxe_rxi' / _GRID
_FINE = _SCANS / 'pops_inpsur_newsec_var_drxe_rxi' / _GRID
_VALIDATION = Path('batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed')

# Archived coarse run labels and rate limits as written in directory names
_COARSE_RUNS = {
    'it2': ('it2', '20.0_4.0'),
    'it3': ('it3', '25.0_5.0'),
    'it4': ('it4', '25.0_5.0'),
    'it5': ('it5', '25.0_5.0'),
    'it6': ('it6', '25.0_5.0'),
    'ct': ('ct', '25.0_5.0'),
    'pt5b': ('pt5b', '25.0_4.0'),
    'pv': ('pv', '15.0_2.5'),
    'som': ('som', '10.0_5.0'),
    'vip': ('vip', '10.0_5.0'),
    'ngf': ('ngf', '15.0_3.0'),
    'tc_htc_tcm': ('tc_htc_tcm_ibkg_spkthr', '15.0_3.0'),
    'ti_tim_ire_irem': ('ti_tim_ire_irem', '15.0_1.5'),
}

_PATHS = {
    'coarse_scan': {
        group: _COARSE / (
            f'exp_{label}_wx_psp_0.5_sz_20_20_rxmax_{limits}_rxmin_1_1_'
            't_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma'
        )
        for group, (label, limits) in _COARSE_RUNS.items()
    },
    'fine_scan': {
        group: _FINE / f'exp_{group}_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma'
        for group in _COARSE_RUNS
    },
    'selection': {
        'cortex': _FINE / 'rxsel_ctx_sm_21',
        'thalamus': _FINE / 'rxsel_thal_sm_41',
    },
    'validation': {
        'cortex': _VALIDATION / 'exp_ctx_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5',
        'thalamus': _VALIDATION / 'exp_thal_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5',
    },
}


def archive_path(stage, group, *, root=_LOCAL_RESULTS):
    """Return the archived input directory under root without accessing the archive."""
    return Path(root) / _PATHS[stage][group]
