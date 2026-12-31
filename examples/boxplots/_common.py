"""Load boxplot inputs and save the example panels."""

import argparse
from pathlib import Path

from matplotlib import pyplot as plt

from src.analysis.firing_rates import read_rates
from src.plotting import boxplots


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / 'demo_outputs' / 'boxplots'
PAPER_SEEDS = range(1000, 1015)
TABLE_PATHS = {
    f'{circuit}.csv': ROOT / 'data' / circuit / 'firing_rates.csv'
    for circuit in ('cortex', 'thalamus', 'full_a1')
}


def save_figure(fig, filename):
    """Save a figure under demo_outputs/boxplots and return its path. """
    name = Path(filename)
    if name.parent != Path('.') or name.suffix.lower() != '.png':
        raise ValueError('filename must be a PNG basename under demo_outputs/boxplots')
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / name
    fig.savefig(path, dpi=180)
    return path


def plot_rates(
    table, runs, populations, value='rate_error', *, ax=None, figsize=None, filename=None,
    horizontal=False, pop_colors=None, legend=True, zero_line=None, show_target=False,
    group_width=0.6, box_width=None, fill_alpha=0.45, reference_alpha=1,
    expected_windows=None, expected_seeds=None, missing_seeds=(),
):
    """Plot rates or signed rate errors in the requested run and population order. """
    if value not in boxplots.VALUE_LABELS:
        raise ValueError(f'value must be one of {tuple(boxplots.VALUE_LABELS)}')
    run_ids = list(runs)
    populations = list(populations)
    for names, kind in ((run_ids, 'runs'), (populations, 'populations')):
        if not names or len(names) != len(set(names)):
            raise ValueError(f'{kind} must contain at least one name and no duplicates')

    path = TABLE_PATHS.get(table, Path(table))
    show_target = show_target and value == 'rate'
    samples, targets = read_rates(
        path, run_ids, populations, value, show_target, expected_windows, expected_seeds, missing_seeds,
    )
    fig, ax = boxplots.plot_rates(
        samples, runs if isinstance(runs, dict) else run_ids, populations, value,
        targets=targets, ax=ax, figsize=figsize, horizontal=horizontal, pop_colors=pop_colors,
        legend=legend, zero_line=zero_line, show_target=show_target, group_width=group_width,
        box_width=box_width, fill_alpha=fill_alpha, reference_alpha=reference_alpha,
    )
    if filename is not None:
        save_figure(fig, filename)
    return fig, ax


def run_panels(panels, description):
    """Save one named panel or all panels selected on the command line. """
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('panel', nargs='?', choices=tuple(panels))
    args = parser.parse_args()
    selected = (args.panel,) if args.panel else panels
    for name in selected:
        fig, _ = panels[name]()
        print(save_figure(fig, f'{name}.png'))
        plt.close(fig)
