"""Reproduce the thalamic firing-rate error and correction panels."""

from src.analysis.input_corrections import read_corrections
from src.plotting.boxplots import plot_corrections
from src.plotting.style import (
    BLUE, BROWN, GREEN, ORANGE, PINK, PURPLE, RED, THAL_POPS,
)

from ._common import PAPER_SEEDS, ROOT, plot_rates, run_panels, save_figure


def fig5d(filename=None):
    """Reproduce the isolated-thalamus rate comparison with correction conditions. """
    runs = {
        'exp_unconnected': ('Surr.', BLUE),
        'exp_connected_220s': ('Full', ORANGE),
        'exp_feedback_correction': ('corr_own', GREEN),
        'exp_static_correction': ('corr_med', RED),
    }
    windows = {
        'exp_unconnected': (7, 10),
        'exp_connected_220s': (200, 220),
        'exp_feedback_correction': (200, 220),
        'exp_static_correction': (200, 220),
    }
    legend = dict(
        loc='upper right', handlelength=0, handletextpad=0, frameon=False,
        labelcolor=[color for _, color in runs.values()], fontsize=12,
    )

    # Use the long controller runs on the same axis as the short surrogate baseline
    fig, ax = plot_rates(
        table='thalamus.csv', runs=runs, populations=THAL_POPS, figsize=(9, 4),
        legend=legend, zero_line='grouped', group_width=0.56, box_width=0.1,
        expected_windows=windows, expected_seeds=PAPER_SEEDS,
    )
    ax.set_yticks(range(-5, 31, 5))
    ax.set_ylim(-9.3, 30)
    ax.set_title('Distance between simulated and target firing rates', fontweight='bold')
    if filename is not None:
        save_figure(fig, filename)
    return fig, ax


def fig5e(filename=None):
    """Reproduce the learned thalamic corrections and their medians. """
    path = ROOT / 'data' / 'thalamus' / 'exp_feedback_correction' / 'input_corrections.json'
    samples, medians = read_corrections(path, THAL_POPS, expected_count=len(PAPER_SEEDS))
    fig, ax = plot_corrections(samples, medians, THAL_POPS)

    # Match the manuscript axis and callouts on the controller-output scale
    ax.set_ylim(-89, 43)
    ax.set_yticks(range(-80, 41, 20))
    ax.tick_params(axis='y', labelleft=False)
    ax.set_ylabel('Correction')
    arrow = dict(arrowstyle='-|>', color='black', linewidth=0.8)
    ax.annotate(
        'Median\ncorrection', xy=(0.25, 0.43), xytext=(0.33, 0.43),
        xycoords='axes fraction', va='center', color=RED, fontweight='bold',
        arrowprops=arrow,
    )
    ax.annotate(
        'Per-trial\ncorrections', xy=(0.24, 0.29), xytext=(0.33, 0.15),
        xycoords='axes fraction', va='center', color=GREEN, fontweight='bold',
        arrowprops=arrow,
    )
    if filename is not None:
        save_figure(fig, filename)
    return fig, ax


def fig_s1(filename=None):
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
    fig, ax = plot_rates(
        table='thalamus.csv', runs=runs, populations=THAL_POPS, figsize=(12, 4.3),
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


if __name__ == '__main__':
    run_panels({'fig5d': fig5d, 'fig5e': fig5e, 'fig_s1': fig_s1}, __doc__)
