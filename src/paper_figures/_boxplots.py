"""Share the seed range and cortical boxplot layout across paper figures."""

from matplotlib import pyplot as plt

from src.plotting.boxplots import plot_rate_table
from src.plotting.style import NGF_POPS, PV_POPS, PYR_POPS, SOM_POPS, VIP_POPS

from ._cli import DATA, save_figure


PAPER_SEEDS = range(1000, 1015)


def plot_cortical_panel(runs, scales, filename):
    """Assemble the pyramidal/NGF, PV/SOM and VIP axes of one cortical panel. """
    fig = plt.figure(figsize=(10, 7), constrained_layout=True)
    grid = fig.add_gridspec(2, 13, hspace=0.12, wspace=0.15)
    axes = (
        fig.add_subplot(grid[0, :]),
        fig.add_subplot(grid[1, :10]),
        fig.add_subplot(grid[1, 11:]),
    )
    groups = (PYR_POPS + NGF_POPS, PV_POPS + SOM_POPS, VIP_POPS[:2])
    labels = dict(
        loc='upper left', handlelength=0, handletextpad=0, frameon=False,
        labelcolor=[color for _, color in runs.values()], fontsize=12,
    )

    # Reproduce each group on its own manuscript scale
    for i, (ax, populations, (limits, ticks)) in enumerate(zip(axes, groups, scales)):
        plot_rate_table(
            DATA / 'cortex' / 'firing_rates.csv', runs=runs, populations=populations, ax=ax,
            legend=labels if i == 0 else False, zero_line='grouped', reference_alpha=0.5,
            group_width=0.56, box_width=0.19,
            expected_windows={run: (7, 10) for run in runs}, expected_seeds=PAPER_SEEDS,
        )
        ax.set_yticks(ticks)
        ax.set_ylim(limits)
    axes[-1].set_ylabel('')
    fig.suptitle('Distance between simulated and target firing rates', fontweight='bold')
    if filename is not None:
        save_figure(fig, filename)
    return fig, axes
