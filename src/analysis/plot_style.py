"""Population orders, colors and visual defaults for A1 figures."""

from matplotlib.colors import to_rgba


BLUE = '#1f77b4'
ORANGE = '#ff7f0e'
GREEN = '#2ca02c'
RED = '#d62728'
PURPLE = '#9467bd'
BROWN = '#8c564b'
PINK = '#e377c2'
COLORS = (BLUE, ORANGE, GREEN, RED, PURPLE, BROWN, PINK, '#7f7f7f', '#bcbd22', '#17becf')

PYR_POPS = ('IT2', 'IT3', 'ITP4', 'ITS4', 'IT5A', 'IT5B', 'IT6', 'CT5A', 'CT5B', 'CT6', 'PT5B')
PV_POPS = ('PV2', 'PV3', 'PV4', 'PV5A', 'PV5B', 'PV6')
SOM_POPS = ('SOM2', 'SOM3', 'SOM4', 'SOM5A', 'SOM5B', 'SOM6')
VIP_POPS = ('VIP2', 'VIP3', 'VIP4', 'VIP5A', 'VIP5B', 'VIP6')
NGF_POPS = ('NGF1', 'NGF2', 'NGF3', 'NGF4', 'NGF5A', 'NGF5B', 'NGF6')
THAL_POPS = ('TC', 'HTC', 'TI', 'IRE', 'TCM', 'TIM', 'IREM')
PAPER_SEEDS = range(1000, 1015)

FULL_A1_POP_COLORS = {
    pop: color
    for populations, color in (
        (('IT2', 'IT3', 'ITP4', 'IT5A', 'IT5B', 'IT6', 'TC', 'TCM'), '#69aad5'),
        (('ITS4', 'PT5B'), '#8aa64a'),
        (('CT5A', 'CT5B', 'CT6', 'HTC'), '#4aa570'),
        (PV_POPS + ('TI', 'TIM'), '#e7590b'),
        (SOM_POPS, '#ffd600'),
        (NGF_POPS, '#ff679d'),
        (VIP_POPS + ('IRE', 'IREM'), '#853c0b'),
    )
    for pop in populations
}

AXIS_LABEL_SIZE = 11
TICK_LABEL_SIZE = 9


def box_style(color, fill_alpha):
    """Return the shared box and marker style for one color. """
    return dict(
        patch_artist=True,
        showmeans=True,
        whis=1.5,
        boxprops=dict(facecolor=to_rgba(color, fill_alpha), edgecolor=color, linewidth=1),
        medianprops=dict(color=color, linewidth=1.5),
        whiskerprops=dict(color=color, linewidth=1.2),
        capprops=dict(color=color, linewidth=1.2),
        meanprops=dict(marker='o', markerfacecolor='white', markeredgecolor='black', markersize=4),
        flierprops=dict(marker='.', markerfacecolor=color, markeredgecolor=color, markersize=5),
    )
