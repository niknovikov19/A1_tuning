"""Reproduce the IT5A maps, rate trace and seed comparison in Figure 2."""

from functools import partial
from pathlib import Path

from matplotlib import pyplot as plt

from src.analysis.batch_json import TARGET_CSV, read_targets
from src.analysis.background_tuning.fit_regions import fit_regions, read_fit_params
from src.analysis.background_tuning.read_rate_grids import COARSE, DEFAULT_GRID_DIR, FINE, read_rate_grids
from src.analysis.background_tuning.select_rates import fine_grid_smoothing_window, select_rates
from src.analysis.sim_data_analyzer.spike_data import SpikeData
from src.analysis.spike_traces import population_rates
from src.plotting.boxplots import plot_rate_table
from src.plotting.firing_rate_maps import plot_coarse_map, plot_fine_map
from src.plotting.style import BLUE

from ._boxplots import PAPER_SEEDS
from ._cli import DATA, panel_parser, render_panels, save_figure


GROUP = 'it5'
POP = 'IT5A'
EDGE_COLORS = ('deepskyblue', 'red', 'limegreen')
SPIKES_PATH = DATA / 'cortex' / 'exp_unconnected_6s_10s' / 'spikes_it5a_seed_1000.npz'
WINDOW_S = (1, 10)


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
        save_figure(fig, filename)
    return fig, ax


def fig2c(filename=None, *, grid_dir=DEFAULT_GRID_DIR, ax=None):
    """Return the IT5A fine panel, optionally saving it as a PNG. """
    _, region = _fit_it5a_region(grid_dir)
    fig, ax = _draw_fig2c(grid_dir, region, ax)
    if filename is not None:
        save_figure(fig, filename)
    return fig, ax


def fig2d(spikes=None):
    """Draw the IT5A rate trace from 1 to 10 s with its target. """
    if spikes is None:
        spikes = SpikeData.load(SPIKES_PATH)
    target = read_targets(TARGET_CSV)['IT5A']

    # Calculate rates over the full recording before selecting the display window
    times, rates = population_rates(spikes, ('IT5A',))['IT5A']
    start, end = WINDOW_S
    in_view = (times >= start) & (times <= end)

    # Show the trace and target on the same physical rate scale
    fig, ax = plt.subplots(figsize=(6, 3.2), layout='constrained')
    ax.plot(times[in_view], rates[in_view], color=BLUE, linewidth=1)
    ax.axhline(target, color='black', linestyle='--', linewidth=0.9, label=f'{target:g} Hz target')
    ax.set(xlim=WINDOW_S, xlabel='Time (s)', ylabel='Firing rate (Hz)', title='IT5A')
    ax.legend(frameon=False, loc='upper right')
    return fig, ax


def fig2e(filename=None):
    """Reproduce the IT5A mean firing-rate distribution across seeds. """
    run = 'exp_unconnected_6s_10s'
    missing_seeds = (1003,)

    # Plot the available 6-10 s rates and their 5 Hz target
    fig, ax = plot_rate_table(
        DATA / 'cortex' / 'firing_rates.csv', runs=[run], populations=['IT5A'], value='rate',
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


PANELS = {'fig2b': fig2b, 'fig2c': fig2c, 'fig2d': fig2d, 'fig2e': fig2e}


def main():
    """Render Figure 2 or one panel, optionally using alternate scan grids. """
    parser = panel_parser(PANELS, __doc__)
    parser.add_argument('--grid-dir', type=Path, default=DEFAULT_GRID_DIR,
                        help='directory containing coarse_scan.csv and fine_scan.csv (for 2B and 2C)')
    args = parser.parse_args()
    panels = dict(PANELS)
    for name in ('fig2b', 'fig2c'):
        panels[name] = partial(panels[name], grid_dir=args.grid_dir)
    try:
        render_panels(panels, args.panel)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
