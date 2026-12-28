"""Draw coarse and fine background-tuning maps."""

from pathlib import Path, PureWindowsPath

from matplotlib import pyplot as plt
import numpy as np

from .read_rate_grids import OUTPUT_DIR


def save_figure(fig, filename, *, subdir='pop_figs'):
    """Save a PNG basename under demo_outputs/background_tuning and return its path. """
    if subdir not in ('fig2_bc', 'pop_figs'):
        raise ValueError('Expected fig2_bc or pop_figs as the output subdirectory')
    name = Path(filename)
    if (
        name.name != str(filename) or name.suffix.lower() != '.png'
        or PureWindowsPath(filename).name != name.name or ':' in name.name
    ):
        raise ValueError('filename must be a PNG basename under demo_outputs/background_tuning')
    output_dir = OUTPUT_DIR / subdir
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / name
    fig.savefig(path, dpi=180)
    return path


def _edges(axis):
    """Use midpoint cell edges within the observed coordinate range. """
    return np.r_[axis[0], (axis[1:] + axis[:-1]) / 2, axis[-1]]


def _draw_map(ax, x, y, rates, cmap):
    """Draw a rate field with coordinate-aligned cells and a Hz colorbar. """
    field = ax.pcolormesh(_edges(x), _edges(y), rates, cmap=cmap, vmin=0, shading='flat')
    ax.figure.colorbar(field, ax=ax, label='Firing rate (Hz)')
    ax.set(xlim=(x[0], x[-1]), ylim=(y[0], y[-1]), ylabel='Inhibitory input (kHz)')


def plot_coarse_map(
    grid, region, *, ax=None, filename=None, cmap='viridis',
    edge_colors=('tab:cyan', 'tab:red', 'tab:green'),
):
    """Plot a coarse firing-rate grid with the fitted search region. """
    if ax is None:
        _, ax = plt.subplots(figsize=(4.4, 4), constrained_layout=True)
    _draw_map(ax, grid.x, grid.y, grid.rates, cmap)

    # Convert the region to kHz and draw the left, right and horizontal edges
    y = np.array([region['rxi0'], region['rxi0'] + region['drxi']]) / 1000
    right = region['rxe0'] / 1000 + (y - y[0]) / region['rxi_rxe_slope']
    left = right - region['drxe'] / 1000
    ax.plot(left, y, '--', color=edge_colors[0])
    ax.plot(right, y, '--', color=edge_colors[1])
    ax.hlines(y, left, right, colors=edge_colors[2], linestyles='--', zorder=3)
    ax.set(
        xlabel='Excitatory input (kHz)',
        xlim=(min(grid.x[0], left.min()), max(grid.x[-1], right.max())),
        ylim=(min(grid.y[0], y[0]), max(grid.y[-1], y[-1])),
    )
    if filename is not None:
        save_figure(ax.figure, filename)
    return ax.figure, ax


def plot_fine_map(
    selection, *, ax=None, filename=None, cmap='viridis',
    contour_color='black', point_color='tab:red',
):
    """Plot the smoothed rate map and the exact contour and vertex used for selection. """
    if ax is None:
        _, ax = plt.subplots(figsize=(4.4, 4), constrained_layout=True)
    _draw_map(ax, selection.offsets / 1000, selection.inhibitory / 1000, selection.rates, cmap)

    # Draw the returned segments and selected vertex in the displayed units
    for segment in selection.segments:
        ax.plot(segment[:, 0] / 1000, segment[:, 1] / 1000, color=contour_color)
    ax.plot(selection.offset / 1000, selection.rxi / 1000, 'o', color=point_color, zorder=4)
    ax.set(xlabel='Excitatory input offset (kHz)', title=f'Target firing rate {selection.target:g} Hz')
    if filename is not None:
        save_figure(ax.figure, filename)
    return ax.figure, ax
