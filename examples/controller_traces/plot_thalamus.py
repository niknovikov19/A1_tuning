"""Reproduce the thalamic controller traces in Figs. S5 and S6."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from src.analysis.controller_traces import read_controller_trace
from src.plotting.controller_traces import plot_controller_traces
from src.plotting.style import BLUE


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / 'data' / 'thalamus' / 'exp_feedback_correction' / 'controller_traces_seed_1000'
OUTPUT_DIR = ROOT / 'demo_outputs' / 'controller_traces'
TITLE = 'Dynamics of rate controller at the second tuning stage'
EXC_POPS = ('TC', 'HTC', 'TCM')
INH_POPS = ('TI', 'IRE', 'TIM', 'IREM')
COLORS = (BLUE, '#d55e00', '#009e73', '#cc79a7')


def plot_thalamic_traces(populations, group, error_limits):
    """Draw a thalamic population group in the paper layout. """
    colors = dict(zip(populations, COLORS))
    traces = {pop: read_controller_trace(DATA_DIR / f'{pop}.csv') for pop in populations}
    fig, axes = plot_controller_traces(
        traces, onset_s=10, lock_s=160, end_s=220, colors=colors, panel_labels='ABCD',
    )
    # Match the manuscript error window and time ticks
    axes[0].set_ylim(*error_limits)
    axes[-1].set_xticks((0, 10, 40, 80, 120, 160, 200, 220))
    fig.suptitle(f'{TITLE} ({group} thalamic populations)', fontsize=16, fontweight='bold')
    return fig, axes


def figS5():
    """Draw the excitatory thalamic traces. """
    return plot_thalamic_traces(EXC_POPS, 'exc.', (-28, 8.5))


def figS6():
    """Draw the inhibitory thalamic traces. """
    return plot_thalamic_traces(INH_POPS, 'inh.', (-11, 10))


def main():
    """Save both supplementary figures or the one selected on the command line. """
    figures = {'figS5': figS5, 'figS6': figS6}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('figure', nargs='?', choices=tuple(figures))
    args = parser.parse_args()
    selected = (args.figure,) if args.figure else figures

    # Write the selected PNGs under the controller trace output folder
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name in selected:
        fig, _ = figures[name]()
        path = OUTPUT_DIR / f'{name}.png'
        fig.savefig(path, dpi=180)
        print(path)
        plt.close(fig)


if __name__ == '__main__':
    main()
