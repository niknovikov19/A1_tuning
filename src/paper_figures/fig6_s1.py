"""Reproduce Figure 6—figure supplement 1, Full A1 fading and correction."""

from matplotlib import pyplot as plt

from src.plotting.boxplots import plot_rate_table
from src.plotting.style import BLUE, GREEN, NGF_POPS, ORANGE, PV_POPS, PYR_POPS, RED, SOM_POPS, THAL_POPS, VIP_POPS

from ._boxplots import PAPER_SEEDS
from ._cli import DATA, run_panels, save_figure


def fig6_s1(filename=None):
    """Reproduce the four-part full A1 comparison of fading and correction. """
    runs = {
        'exp_connected': ('No E–E fading, no correction', BLUE),
        'exp_connected_corrected': ('No E–E fading, with correction', ORANGE),
        'exp_ee_fading': ('E–E fading, no correction', GREEN),
        'exp_ee_fading_corrected_15s_15seeds': ('E–E fading, with correction', RED),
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
        plot_rate_table(
            DATA / 'full_a1' / 'firing_rates.csv', runs=runs, populations=populations, ax=ax,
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


PANELS = {'fig6_s1': fig6_s1}


if __name__ == '__main__':
    run_panels(PANELS, __doc__)
