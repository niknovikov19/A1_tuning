"""Reproduce the full A1 firing-rate error panels."""

from matplotlib import pyplot as plt

from analysis.boxplots import plot_rates, run_panels, save_figure
from analysis.plot_style import (
    BLUE, GREEN, NGF_POPS, ORANGE, PAPER_SEEDS, PV_POPS, PYR_POPS, RED, SOM_POPS, THAL_POPS,
    VIP_POPS,
)


def fig6a(filename=None):
    """Reproduce the six horizontal groups from the corrected full A1 run. """
    run = 'ee_fading_corrected/20s_15seeds'
    pyramids = ('IT2', 'IT3', 'ITP4', 'ITS4', 'IT5A', 'CT5A', 'IT5B', 'CT5B', 'PT5B', 'IT6', 'CT6')
    vip = VIP_POPS[:2]
    groups = (pyramids, PV_POPS, vip, SOM_POPS, NGF_POPS, THAL_POPS)
    scales = (
        ((-0.95, 0.76), (-0.8, 0)),
        ((-6, 15), (0, 10)),
        ((-1.4, 11.2), (0, 8)),
        ((-4.8, 5.8), (0, 5)),
        ((-0.53, 0.88), (0, 0.8)),
        ((-13.2, 33), (0, 25)),
    )
    colors = (
        (('IT2', 'IT3', 'ITP4', 'IT5A', 'IT5B', 'IT6', 'TC', 'TCM'), '#69aad5'),
        (('ITS4', 'PT5B'), '#8aa64a'),
        (('CT5A', 'CT5B', 'CT6', 'HTC'), '#4aa570'),
        (PV_POPS + ('TI', 'TIM'), '#e7590b'),
        (SOM_POPS, '#ffd600'),
        (NGF_POPS, '#ff679d'),
        (vip + ('IRE', 'IREM'), '#853c0b'),
    )
    pop_colors = {pop: color for populations, color in colors for pop in populations}

    # Arrange the independent rate scales in the two columns of the manuscript
    fig = plt.figure(figsize=(5.5, 8), constrained_layout=True)
    grid = fig.add_gridspec(1, 2, wspace=0.12)
    left = grid[0, 0].subgridspec(3, 1, height_ratios=(11, 6, 2), hspace=0.18)
    right = grid[0, 1].subgridspec(3, 1, height_ratios=(6, 7, 7), hspace=0.18)
    axes = tuple(fig.add_subplot(cell) for cell in (*left, *right))
    for ax, populations, (limits, ticks) in zip(axes, groups, scales):
        plot_rates(
            table='full_a1.csv', runs=[run], populations=populations, ax=ax,
            horizontal=True, pop_colors=pop_colors, legend=False, zero_line=True,
            box_width=0.7, fill_alpha=0.85, reference_alpha=0.7,
            expected_windows={run: (15, 20)}, expected_seeds=PAPER_SEEDS,
        )
        ax.set_xticks(ticks)
        ax.set_xlim(limits)
        ax.set_xlabel('')
        ax.grid(axis='x', alpha=0.25)
    fig.suptitle('Deviation from target rate, Hz', fontweight='bold')
    if filename is not None:
        save_figure(fig, filename)
    return fig, axes


def fig_s2(filename=None):
    """Reproduce the four-part full A1 comparison of fading and correction. """
    runs = {
        'recurrent': ('No E–E fading, no correction', BLUE),
        'recurrent_corrected': ('No E–E fading, with correction', ORANGE),
        'ee_fading': ('E–E fading, no correction', GREEN),
        'ee_fading_corrected/15s_15seeds': ('E–E fading, with correction', RED),
    }
    groups = (PYR_POPS + NGF_POPS, PV_POPS + SOM_POPS, VIP_POPS[:2], THAL_POPS)
    titles = ('Cortex: pyramidal + NGF', 'Cortex: PV + SOM', 'Cortex: VIP', 'Thalamus')
    scales = (
        ((-1.6, 4), range(-1, 4)),
        ((-10.5, 28.5), range(-10, 21, 10)),
        ((-3, 25.5), range(0, 26, 5)),
        ((-17.5, 49), range(-10, 41, 10)),
    )

    # Keep the manuscript's wide A, B and D axes and narrow VIP axis
    fig = plt.figure(figsize=(13, 8.8), constrained_layout=True)
    grid = fig.add_gridspec(3, 3, width_ratios=(6, 0.5, 1), hspace=0.15)
    axes = (
        fig.add_subplot(grid[0, :]),
        fig.add_subplot(grid[1, 0]),
        fig.add_subplot(grid[1, 2]),
        fig.add_subplot(grid[2, :]),
    )
    legend = dict(loc='upper right', frameon=False, ncol=2, fontsize=10)
    for i, (ax, populations, title, (limits, ticks)) in enumerate(zip(axes, groups, titles, scales)):
        plot_rates(
            table='full_a1.csv', runs=runs, populations=populations, ax=ax,
            legend=legend if i == 0 else False, zero_line='grouped', group_width=0.8,
            expected_windows={run: (10, 15) for run in runs}, expected_seeds=PAPER_SEEDS,
        )
        ax.set_yticks(ticks)
        ax.set_ylim(limits)
        ax.set_title(title, loc='left')
        for spine in ('top', 'right'):
            ax.spines[spine].set_visible(False)
        ax.annotate(
            'ABCD'[i], (0, 1), xycoords='axes fraction', xytext=(-8, 5),
            textcoords='offset points', ha='right', fontweight='bold',
        )
    fig.suptitle(
        'Distance between simulated and target firing rates (full A1 model)',
        fontweight='bold',
    )
    if filename is not None:
        save_figure(fig, filename)
    return fig, axes


if __name__ == '__main__':
    run_panels({'fig6a': fig6a, 'fig_s2': fig_s2}, __doc__)
