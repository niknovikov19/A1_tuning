"""Fit fine-scan search regions from coarse A1 firing-rate maps."""

from matplotlib.figure import Figure
import numpy as np
from scipy.ndimage import gaussian_filter

from .batch_utils import load_scan_maps


def load_coarse_maps(run, populations):
    """Load an archived coarse run as a rate array on rxe, rxi and pop axes."""
    maps = load_scan_maps(run, {'rxe': 'rxe', 'rxi': 'rxi'}, {'rate': 'rates'}, populations)
    return maps['rate']


def _segment_length(segment):
    return np.hypot(np.diff(segment[:, 0]), np.diff(segment[:, 1])).sum()


def _select_segment(axes, x, y, values, level, *, smoothed):
    contours = axes.contour(x, y, np.ma.masked_invalid(values - level), levels=[0])
    segments = [seg for seg in contours.allsegs[0] if len(seg) >= (4 if smoothed else 1)]
    if not segments:
        raise ValueError(f'No suitable contour at {level} Hz')
    if smoothed:
        return max(segments, key=_segment_length)
    return min(segments, key=lambda seg: seg[:, 0].min())


def fit_region(rate, low, high, margins, *, smooth_sigma=0):
    """Fit one parallelogram from a coarse firing-rate map indexed in Hz."""
    # The notebook fits contours in kHz and writes the geometry in Hz.
    k = 1e-3
    x, y = rate.rxe.values * k, rate.rxi.values * k
    values = rate.transpose('rxe', 'rxi').values.astype(float)
    if smooth_sigma:
        values = gaussian_filter(values, sigma=smooth_sigma)

    axes = Figure().subplots()
    left, right = [
        _select_segment(axes, x, y, values.T, level, smoothed=bool(smooth_sigma))
        for level in (low, high)
    ]
    x1, y1 = right[right[:, 0].argmin()]
    x2, y2 = right[right[:, 0].argmax()]
    if x1 == x2:
        raise ValueError('The high-rate contour has no horizontal span')
    slope = float(np.round((y2 - y1) / (x2 - x1), 3))
    if slope == 0:
        raise ValueError('The rounded high-rate contour slope is zero')

    gap = np.max(x1 + (left[:, 1] - y1) / slope - left[:, 0])
    margin_left, margin_right = margins
    width = gap * (1 + margin_left)
    right_x = x1 + gap * margin_right
    bottom_y = y.min()
    bottom_x = (bottom_y - y1) / slope + right_x
    if bottom_x < 0:
        bottom_x = 0
        bottom_y = y1 + slope * (bottom_x - right_x)

    geometry = {
        'rxe0': bottom_x, 'rxi0': bottom_y, 'drxe': width, 'drxi': y2 - bottom_y,
    }
    region = {key: int(value / k / 10) * 10 for key, value in geometry.items()}
    if region['drxe'] <= 0 or region['drxi'] <= 0:
        raise ValueError('The fitted region has nonpositive width or height')
    return {**region, 'rxi_rxe_slope': slope}


def fit_regions(rate_maps, params):
    """Apply the saved group fitting settings and return a fine-scan JSON payload."""
    populations = params['pops']
    low, high = params['r_levels']
    levels = high if isinstance(high, list) else [high] * len(populations)
    regions = {}
    for pop, level in zip(populations, levels, strict=True):
        try:
            regions[pop] = fit_region(
                rate_maps.sel(pop=pop), low, level, params['r_margins'],
                smooth_sigma=params.get('smooth_sigma', 0),
            )
        except ValueError as error:
            raise ValueError(f'{pop}: {error}') from error
    return {'regions': regions, 'params': params}
