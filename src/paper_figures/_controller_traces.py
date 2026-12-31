"""Share the seed-1000 timing and layout of the Figure 5 controller traces."""

from src.analysis.controller_traces import read_controller_trace
from src.plotting.controller_traces import plot_controller_traces
from src.plotting.style import BLUE

from ._cli import DATA


DATA_DIR = DATA / 'thalamus' / 'exp_feedback_correction' / 'controller_traces_seed_1000'
TITLE = 'Dynamics of rate controller at the second tuning stage'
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
