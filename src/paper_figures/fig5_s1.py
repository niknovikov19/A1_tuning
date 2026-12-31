"""Reproduce Figure 5—figure supplement 1, isolated-thalamus fading."""

from src.plotting.boxplots import plot_rate_table
from src.plotting.style import BLUE, BROWN, GREEN, ORANGE, PINK, PURPLE, RED, THAL_POPS

from ._boxplots import PAPER_SEEDS
from ._cli import DATA, run_panels, save_figure


def fig5_s1(filename=None):
    """Reproduce the seven-way isolated-thalamus fading comparison. """
    runs = {
        'exp_unconnected': ('All-surrogate', BLUE),
        'exp_frozen_irem_ti': ('IREM→TI frozen', ORANGE),
        'exp_frozen_irem_ire': ('IREM→IRE frozen', GREEN),
        'exp_connected_10s': ('Fully recurrent', RED),
        'exp_fading': ('Faded from all-surrogate', PURPLE),
        'exp_fading_irem_ti': ('Faded IREM→TI', BROWN),
        'exp_fading_irem_ire': ('Faded IREM→IRE', PINK),
    }

    # Keep all seven boxes and the legend on the manuscript's single axis
    fig, ax = plot_rate_table(
        DATA / 'thalamus' / 'firing_rates.csv', runs=runs, populations=THAL_POPS, figsize=(12, 4.3),
        legend=dict(loc='upper right', frameon=False, ncol=4, fontsize=9),
        zero_line='grouped', group_width=0.76, box_width=0.085,
        expected_windows={run: (7, 10) for run in runs}, expected_seeds=PAPER_SEEDS,
    )
    ax.set_yticks(range(-10, 31, 10))
    ax.set_ylim(-11, 38)
    ax.set_title(
        'Distance between simulated and target firing rates (isolated thalamus)',
        fontweight='bold',
    )
    if filename is not None:
        save_figure(fig, filename)
    return fig, ax


PANELS = {'fig5_s1': fig5_s1}


if __name__ == '__main__':
    run_panels(PANELS, __doc__)
