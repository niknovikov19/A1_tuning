"""Plot the coarse and fine background-tuning maps for one population."""

import argparse
from pathlib import Path

from matplotlib import pyplot as plt

from src.analysis.batch_json import TARGET_CSV, read_targets
from src.analysis.background_tuning.fit_regions import fit_regions, read_fit_params
from src.analysis.background_tuning.read_rate_grids import COARSE, DEFAULT_GRID_DIR, FINE, ROOT, read_rate_grids
from src.analysis.background_tuning.select_rates import fine_grid_smoothing_window, select_rates
from src.plotting.firing_rate_maps import plot_coarse_map, plot_fine_map

from src.plotting.save_png import save_png


OUTPUT_DIR = ROOT / 'demo_outputs' / 'exploration' / 'population_maps'


def plot_population_maps(pop_name, filename=None, *, grid_dir=DEFAULT_GRID_DIR):
    """Return the figure and both map axes, optionally saving the figure as a PNG. """
    # Infer the scan group from the coarse grid and require a matching fine grid
    coarse = read_rate_grids(COARSE, grid_dir, pop_name=pop_name)
    if len(coarse) != 1:
        groups = ', '.join(sorted(coarse))
        raise ValueError(f'{pop_name}: coarse scan matches multiple groups ({groups})')
    group, grids = next(iter(coarse.items()))
    fine = read_rate_grids(FINE, grid_dir, group=group, pop_name=pop_name)[group][pop_name]

    # Recompute the region and the selected input using the study settings
    fit = fit_regions(group, grids, read_fit_params(group), pop_name=pop_name)
    region = fit['regions'][pop_name]
    targets = read_targets(TARGET_CSV)
    if pop_name not in targets:
        raise ValueError(f'{group}/{pop_name}: missing firing-rate target in {TARGET_CSV}')
    try:
        selection = select_rates(fine, region, targets[pop_name], sm_win=fine_grid_smoothing_window(pop_name))
    except ValueError as error:
        raise ValueError(f'{group}/{pop_name}: {error}') from error

    # Draw the same region, target contour and selected vertex on one figure
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), constrained_layout=True)
    try:
        ax_coarse, ax_fine = axes
        plot_coarse_map(grids[pop_name], region, ax=ax_coarse)
        plot_fine_map(selection, ax=ax_fine)
        fig.suptitle(pop_name)
        ax_coarse.set_title('Coarse scan and fitted region')
        ax_fine.set_title(f'Fine scan and {selection.target:g} Hz target')
        if filename is not None:
            save_png(fig, filename, OUTPUT_DIR)
    except Exception:
        plt.close(fig)
        raise
    return fig, (ax_coarse, ax_fine)


def main():
    """Save both maps for the requested population and print the PNG path. """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pop_name', help='population name as it appears in the scan CSVs (e.g. TC)')
    parser.add_argument('--grid-dir', type=Path, default=DEFAULT_GRID_DIR,
                        help='directory containing coarse_scan.csv and fine_scan.csv')
    args = parser.parse_args()
    try:
        fig, _ = plot_population_maps(args.pop_name, grid_dir=args.grid_dir)
        try:
            print(save_png(fig, f'{args.pop_name}_maps.png', OUTPUT_DIR))
        finally:
            plt.close(fig)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
