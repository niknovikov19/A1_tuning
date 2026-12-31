"""Reproduce the cortical firing-rate panels."""

from matplotlib import pyplot as plt

from src.analysis.boxplots import plot_rates, run_panels, save_figure
from src.analysis.plot_style import (
    BLUE, GREEN, NGF_POPS, ORANGE, PAPER_SEEDS, PV_POPS, PYR_POPS, RED, SOM_POPS, VIP_POPS,
)


def _cortical_panel(runs, scales, filename):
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
        plot_rates(
            table='cortex.csv', runs=runs, populations=populations, ax=ax,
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


def fig2e(filename=None):
    """Reproduce the IT5A mean firing-rate distribution across seeds. """
    run = 'exp_unconnected_6s_10s'
    missing_seeds = (1003,)

    # Plot the available 6-10 s rates and their 5 Hz target
    fig, ax = plot_rates(
        table='cortex.csv', runs=[run], populations=['IT5A'], value='rate',
        figsize=(3.3, 3.4), show_target=True, group_width=1.1, box_width=0.55,
        expected_windows={run: (6, 10)}, expected_seeds=PAPER_SEEDS, missing_seeds=missing_seeds,
    )
    count = len(PAPER_SEEDS) - len(missing_seeds)
    ax.set_xticklabels([f'IT5A (n = {count})'], rotation=0)
    ax.set_yticks((4.9, 5, 5.1, 5.2, 5.3, 5.4))
    ax.set_ylim(4.82, 5.49)
    ax.set_ylabel(r'$R_P$, Hz')
    ax.text(0.47, 5, r'$r_P^0$', va='center')
    ax.set_title('Average firing rate\nacross random seeds')
    if filename is not None:
        save_figure(fig, filename)
    return fig, ax


def fig3c(filename=None):
    """Reproduce the fully decoupled and recurrent cortical rate comparison. """
    runs = {
        'exp_unconnected': ('Surr.', BLUE),
        'exp_connected': ('Full', ORANGE),
    }
    scales = (
        ((-1, 3.45), range(-1, 4)),
        ((-4.1, 4.8), range(-4, 5, 2)),
        ((-3.2, 14.4), (-2.5, 0, 2.5, 5, 7.5, 10, 12.5)),
    )
    return _cortical_panel(runs, scales, filename)


def fig4c(filename=None):
    """Reproduce the frozen and restored cortical E-E rate comparison. """
    runs = {
        'exp_ee_surrogate': ('ee_surr', GREEN),
        'exp_ee_fading': ('ee_fade', RED),
    }
    scales = (
        ((-0.69, 0.76), (-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6)),
        ((-3.7, 4.7), (-2, 0, 2, 4)),
        ((-1.15, 4.25), range(-1, 5)),
    )
    return _cortical_panel(runs, scales, filename)


if __name__ == '__main__':
    run_panels({'fig2e': fig2e, 'fig3c': fig3c, 'fig4c': fig4c}, __doc__)
