"""Plot the IT5A background-tuning maps from Fig. 2."""

import argparse
from pathlib import Path

from matplotlib import pyplot as plt

from src.analysis.batch_json import TARGET_CSV, read_targets
from src.analysis.background_tuning.fit_regions import fit_regions, read_fit_params
from src.analysis.background_tuning.plot_maps import plot_coarse_map, plot_fine_map, save_figure
from src.analysis.background_tuning.read_rate_grids import COARSE, DEFAULT_GRID_DIR, FINE, read_rate_grids
from src.analysis.background_tuning.select_rates import select_rates

from .fit_regions_and_select_rates import fine_grid_smoothing_window


GROUP = 'it5'
POP = 'IT5A'
EDGE_COLORS = ('deepskyblue', 'red', 'limegreen')


def _fit_it5a_region(grid_dir):
    """Load and fit only the IT5A coarse scan. """
    grids = read_rate_grids(COARSE, grid_dir, group=GROUP, pop_name=POP)[GROUP]
    fit = fit_regions(GROUP, grids, read_fit_params(GROUP), pop_name=POP)
    return grids[POP], fit['regions'][POP]


def _draw_fig2b(grid, region, ax=None):
    """Draw the IT5A coarse panel with the manuscript axes and region colors. """
    fig, ax = plot_coarse_map(grid, region, ax=ax, edge_colors=EDGE_COLORS)
    ax.set(
        title='IT5A average firing rate',
        xlabel=r'$r_{XP}^e$ (kHz)',
        ylabel=r'$r_{XP}^i$ (kHz)',
        xticks=(0, 10, 20),
        yticks=(1, 2, 3, 4, 5),
        xlim=(-5.8, 25),
        ylim=(0, 5),
    )
    ax.text(0.49, 0.47, r'$Q_P$', transform=ax.transAxes,
            bbox=dict(facecolor='white', edgecolor='black'))
    return fig, ax


def _draw_fig2c(grid_dir, region, ax=None):
    """Compute the IT5A selection and draw its map with the simulation target. """
    grids = read_rate_grids(FINE, grid_dir, group=GROUP, pop_name=POP)[GROUP]
    targets = read_targets(TARGET_CSV)
    try:
        selection = select_rates(grids[POP], region, targets[POP], sm_win=fine_grid_smoothing_window(POP))
    except (KeyError, ValueError) as error:
        raise ValueError(f'{GROUP}/{POP}: {error}') from error
    fig, ax = plot_fine_map(selection, ax=ax, point_color=EDGE_COLORS[1])

    # Format the panel in the manuscript's offset coordinates
    ax.set(
        title='IT5A average firing rate',
        xlabel=r'$\Delta r_{XP}^e$ (kHz)',
        ylabel=r'$r_{XP}^i$ (kHz)',
        xticks=(-6, -4, -2, 0),
        yticks=(0, 1, 2, 3, 4),
    )
    edge_style = dict(transform=ax.transAxes, clip_on=False, zorder=3, linewidth=2)
    for x, color in zip((0, 1), EDGE_COLORS[:2]):
        ax.plot([x, x], [0, 1], '--', color=color, **edge_style)
    for y in (0, 1):
        ax.plot([0, 1], [y, y], '--', color=EDGE_COLORS[2], **edge_style)

    # Label the actual contour level and the corresponding selected input
    box = dict(facecolor='white', edgecolor='black')
    ax.text(0.10, 0.83, r'$Q_P$', transform=ax.transAxes, bbox=box)
    segment = max(selection.segments, key=len)
    y0, y1 = selection.inhibitory[[0, -1]]
    annotation_height = y0 + 0.65 * (y1 - y0)
    point = segment[abs(segment[:, 1] - annotation_height).argmin()] / 1000
    ax.annotate(
        f'Target {selection.target:g} Hz', xy=point, xytext=(0.96, 0.89), textcoords='axes fraction',
        ha='right', bbox=box, arrowprops=dict(arrowstyle='->'),
    )
    ax.annotate(
        r'$h_P^*$', xy=(selection.offset / 1000, selection.rxi / 1000),
        xytext=(0.84, 0.48), textcoords='axes fraction',
        bbox=dict(facecolor='white', edgecolor=EDGE_COLORS[1]),
        arrowprops=dict(arrowstyle='->', color=EDGE_COLORS[1]),
    )
    return fig, ax


def fig2b(filename=None, *, grid_dir=DEFAULT_GRID_DIR, ax=None):
    """Return the IT5A coarse panel, optionally saving it as a PNG. """
    grid, region = _fit_it5a_region(grid_dir)
    fig, ax = _draw_fig2b(grid, region, ax)
    if filename is not None:
        save_figure(fig, filename, subdir='fig2_bc')
    return fig, ax


def fig2c(filename=None, *, grid_dir=DEFAULT_GRID_DIR, ax=None):
    """Return the IT5A fine panel, optionally saving it as a PNG. """
    _, region = _fit_it5a_region(grid_dir)
    fig, ax = _draw_fig2c(grid_dir, region, ax)
    if filename is not None:
        save_figure(fig, filename, subdir='fig2_bc')
    return fig, ax


def main():
    """Save one or both panels, sharing the IT5A fit when both are requested. """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('panel', nargs='?', choices=('fig2b', 'fig2c'))
    parser.add_argument('--grid-dir', type=Path, default=DEFAULT_GRID_DIR,
                        help='directory containing coarse_scan.csv and fine_scan.csv')
    args = parser.parse_args()
    try:
        grid, region = _fit_it5a_region(args.grid_dir)
        for panel in (args.panel,) if args.panel else ('fig2b', 'fig2c'):
            if panel == 'fig2b':
                fig, _ = _draw_fig2b(grid, region)
            else:
                fig, _ = _draw_fig2c(args.grid_dir, region)
            try:
                print(save_figure(fig, f'{panel}.png', subdir='fig2_bc'))
            finally:
                plt.close(fig)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
