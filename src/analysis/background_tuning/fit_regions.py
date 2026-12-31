"""Fit fine-scan search regions from coarse firing-rate grids."""

from matplotlib.figure import Figure
import numpy as np
from scipy.ndimage import gaussian_filter

from src.analysis.batch_json import field, read_object

from .read_rate_grids import REFERENCE_DIR


def read_fit_params(group):
    """Read only the fitting parameters from the reference group JSON. """
    path = REFERENCE_DIR / 'fine_scan_regions' / f'regions_{group}.json'
    return field(read_object(path), 'params', dict, path)


def _segment_length(segment):
    """Measure the length of the polyline in coordinate units. """
    return np.hypot(np.diff(segment[:, 0]), np.diff(segment[:, 1])).sum()


def _select_segment(ax, x, y, values, level, *, smoothed):
    """Choose the longest smoothed contour or the leftmost raw contour. """
    if not values.min() < level < values.max():
        raise ValueError(f'No contour at {level} Hz')
    contour = ax.contour(x, y, values - level, levels=[0])
    segments = [seg for seg in contour.allsegs[0] if len(seg) >= (4 if smoothed else 1)]
    if not segments:
        raise ValueError(f'No suitable contour at {level} Hz')
    if smoothed:
        return max(segments, key=_segment_length)
    return min(segments, key=lambda seg: seg[:, 0].min())


def fit_region(grid, low, high, margins, *, smooth_sigma=0):
    """Fit one parallelogram in kHz and return geometry in Hz. """
    x, y = grid.x, grid.y
    values = grid.rates.filled(np.nan)
    if smooth_sigma:
        values = gaussian_filter(values, sigma=smooth_sigma)

    # Approximate the selected high-rate contour by a line through its extrema
    ax = Figure().subplots()
    left, right = [
        _select_segment(ax, x, y, values, level, smoothed=bool(smooth_sigma))
        for level in (low, high)
    ]
    x1, y1 = right[right[:, 0].argmin()]
    x2, y2 = right[right[:, 0].argmax()]
    if x1 == x2:
        raise ValueError('The high-rate contour has no horizontal span')
    slope = float(np.round((y2 - y1) / (x2 - x1), 3))
    if slope == 0:
        raise ValueError('The rounded high-rate contour slope is zero')

    # Extend the search strip by the saved margins and clip its origin
    gap = np.max(x1 + (left[:, 1] - y1) / slope - left[:, 0])
    margin_left, margin_right = margins
    width = gap * (1 + margin_left)
    right_x = x1 + gap * margin_right
    bottom_y = y.min()
    bottom_x = (bottom_y - y1) / slope + right_x
    if bottom_x < 0:
        bottom_x = 0
        bottom_y = y1 + slope * (bottom_x - right_x)

    # Truncate the four dimensions to the historical 10 Hz precision
    geometry = {'rxe0': bottom_x, 'rxi0': bottom_y, 'drxe': width, 'drxi': y2 - bottom_y}
    region = {key: int(value / 1e-3 / 10) * 10 for key, value in geometry.items()}
    if region['drxe'] <= 0 or region['drxi'] <= 0:
        raise ValueError('The fitted region has nonpositive width or height')
    return {**region, 'rxi_rxe_slope': slope}


def fit_regions(group, grids, params, *, pop_name=None):
    """Apply the saved group settings to all populations or one requested population. """
    populations = params.get('pops')
    if populations is None:
        if len(grids) != 1:
            raise ValueError(f'{group}: fit settings must list populations for a multi-population grid')
        populations = list(grids)

    # Match high-rate levels in the saved population order
    low, high = params['r_levels']
    levels = high if isinstance(high, list) else [high] * len(populations)
    if len(levels) != len(populations) or len(set(populations)) != len(populations):
        raise ValueError(f'{group}: fit settings must pair unique populations with high-rate levels')
    if pop_name is not None and pop_name not in populations:
        raise ValueError(f'{group}/{pop_name}: missing population in fit settings')

    regions = {}
    for pop, level in zip(populations, levels):
        if pop_name is not None and pop != pop_name:
            continue
        if pop not in grids:
            raise ValueError(f'{group}/{pop}: missing coarse observations')
        try:
            regions[pop] = fit_region(
                grids[pop], low, level, params['r_margins'],
                smooth_sigma=params.get('smooth_sigma', 0),
            )
        except ValueError as error:
            raise ValueError(f'{group}/{pop}: {error}') from error
    return {'params': params, 'regions': regions}
