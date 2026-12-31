"""Select background input rates from fine firing-rate grids."""

from dataclasses import dataclass

from matplotlib.figure import Figure
import numpy as np
from scipy.interpolate import interp1d
from scipy.ndimage import gaussian_filter


THALAMIC_POPULATIONS = ('TC', 'HTC', 'TI', 'IRE', 'TCM', 'TIM', 'IREM')


@dataclass
class RateSelection:
    """Store the smoothed rate grid, target contour and selected inputs in Hz. """

    offsets: np.ndarray
    inhibitory: np.ndarray
    rates: np.ma.MaskedArray
    segments: list
    index: int
    offset: float
    rxe: float
    rxi: float
    target: float


def _upsample_and_smooth(values, x, y, offsets, inhibitory, sigma):
    """Interpolate along each axis and smooth with the original mask footprint. """
    # Interpolate x then y to match the historical separable interpolation
    upsampled = interp1d(x, values, axis=1, assume_sorted=True)(offsets)
    upsampled = interp1d(y, upsampled, axis=0, assume_sorted=True)(inhibitory)
    measured = interp1d(x, np.isfinite(values), axis=1, kind='nearest', assume_sorted=True)(offsets)
    measured = interp1d(y, measured, axis=0, kind='nearest', assume_sorted=True)(inhibitory)

    # Normalize the Gaussian using only finite interpolated samples
    if sigma:
        valid = np.isfinite(upsampled)
        numerator = gaussian_filter(np.where(valid, upsampled, 0), sigma, mode='constant')
        denominator = gaussian_filter(valid.astype(float), sigma, mode='constant')
        upsampled = np.full_like(numerator, np.nan)
        np.divide(numerator, denominator, out=upsampled, where=denominator != 0)
    return np.ma.masked_where(~measured.astype(bool) | ~np.isfinite(upsampled), upsampled)


def fine_grid_smoothing_window(pop_name):
    """Return the study's fine-grid Gaussian window for this population. """
    return 41 if pop_name in THALAMIC_POPULATIONS else 21


def select_rates(grid, region, target, *, sm_win):
    """Smooth one fine grid and select the middle vertex of its target contour. """
    if not np.isfinite(target) or not np.isfinite(sm_win) or sm_win < 0:
        raise ValueError('Expected a finite target and a finite nonnegative smoothing window')
    rxi0 = region['rxi0']
    x = np.linspace(-region['drxe'], 0, len(grid.x))
    y = np.linspace(rxi0, rxi0 + region['drxi'], len(grid.y))
    offsets = np.linspace(x[0], x[-1], 200)
    inhibitory = np.linspace(y[0], y[-1], 200)
    rates = _upsample_and_smooth(grid.rates.filled(np.nan), x, y, offsets, inhibitory, sm_win / 3.5)

    # Extract contour paths in Matplotlib's order, retaining their segment boundaries
    if not rates.count() or not rates.min() < target < rates.max():
        raise ValueError(f'No contour at {target:g} Hz')
    ax = Figure().subplots()
    contour = ax.contour(offsets, inhibitory, rates, levels=[target])
    segments = [segment for segment in contour.allsegs[0] if len(segment)]
    if not segments:
        raise ValueError(f'No contour at {target:g} Hz')

    # Convert the middle contour vertex to physical inputs in Hz
    points = np.concatenate(segments)
    index = len(points) // 2
    offset, rxi = map(float, points[index])
    rxe = max(0, region['rxe0'] + (rxi - rxi0) / region['rxi_rxe_slope'] + offset)
    return RateSelection(offsets, inhibitory, rates, segments, index, offset, rxe, rxi, target)
