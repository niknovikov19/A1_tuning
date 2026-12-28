"""Condition settings for the FADE experiments in Figs. 3C and 4C."""

PYR_POPS = ('IT2', 'IT3', 'ITP4', 'ITS4', 'IT5A', 'IT5B', 'IT6',
            'CT5A', 'CT5B', 'CT6', 'PT5B')
PV_POPS = ('PV2', 'PV3', 'PV4', 'PV5A', 'PV5B', 'PV6')
SOM_POPS = ('SOM2', 'SOM3', 'SOM4', 'SOM5A', 'SOM5B', 'SOM6')
VIP_POPS = ('VIP2', 'VIP3', 'VIP4', 'VIP5A', 'VIP5B', 'VIP6')
NGF_POPS = ('NGF1', 'NGF2', 'NGF3', 'NGF4', 'NGF5A', 'NGF5B', 'NGF6')

CORTEX_POPS = PYR_POPS + PV_POPS + SOM_POPS + VIP_POPS + NGF_POPS
CONNS_EE = tuple((pre, post) for pre in PYR_POPS for post in PYR_POPS)
DURATION = 10000
T0_CALC = 7000

# Current FADE source schedule in ms and recurrent multiplier
FADER_PTS = [(0, 0), (3000, 0), (5000, 1), (DURATION, 1)]

PRESETS = {
    'unconnected': {
        'exp_label': 'ctx_unconn', 'conns_frozen': 'all', 'fader_on': False,
    },
    'recurrent': {
        'exp_label': 'ctx_ee_1', 'conns_frozen': (), 'fader_on': False,
    },
    'ee_surrogate': {
        'exp_label': 'ctx_ee_0', 'conns_frozen': CONNS_EE, 'fader_on': False,
    },
    'ee_fading': {
        'exp_label': 'ctx_ee_fade', 'conns_frozen': (), 'fader_on': True,
    },
}
