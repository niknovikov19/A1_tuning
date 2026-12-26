"""Select background input rates from A1 fine-scan maps."""

import json

from matplotlib.figure import Figure
import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter
import xarray as xr


def map_from_grid(grid, region, *, n_drxe, n_rxi):
    """Attach physical coordinates to a grid indexed by scan position."""
    grid = grid.reindex(drxe_pos=np.arange(n_drxe), rxi_pos=np.arange(n_rxi))
    rxi0 = region['rxi0']
    return grid.assign_coords(
        drxe=('drxe_pos', np.linspace(-region['drxe'], 0, n_drxe)),
        rxi=('rxi_pos', np.linspace(rxi0, rxi0 + region['drxi'], n_rxi)),
    ).swap_dims({'drxe_pos': 'drxe', 'rxi_pos': 'rxi'})


def _upsample_and_smooth(data, coords, sigma):
    """Interpolate, then Gaussian-smooth while preserving the missing grid cells."""
    upsampled = data.interp(coords)
    values = np.asarray(upsampled.values, dtype=float)
    mask = data.notnull().astype(float).interp(coords, method='nearest').values.astype(bool)

    if sigma:
        valid = np.isfinite(values)
        signal = np.where(valid, values, 0.0)
        numerator = gaussian_filter(signal, sigma, mode='constant', cval=0.0)
        denominator = gaussian_filter(valid.astype(float), sigma, mode='constant', cval=0.0)
        values = np.full_like(numerator, np.nan)
        np.divide(numerator, denominator, out=values, where=denominator != 0)
    values[~mask] = np.nan
    return xr.DataArray(values, coords=upsampled.coords, dims=upsampled.dims)


def _find_contour(rate, target):
    values = np.ma.masked_invalid(rate.transpose('rxi', 'drxe').values)
    axes = Figure().subplots()
    contour = axes.contour(rate.drxe.values, rate.rxi.values, values, levels=[target])
    return [segment for segment in contour.allsegs[0] if len(segment)]


def calc_rxe(region, rxi, drxe):
    """Convert a horizontal offset from the right edge to an excitatory rate."""
    rxe_right = region['rxe0'] + (rxi - region['rxi0']) / region['rxi_rxe_slope']
    return np.maximum(rxe_right + drxe, 0)


def select_rates(rate_map, region, pop, target, *, sm_win, n_grid=200):
    """Return the selection metadata, smoothed maps and target contour segments.

    The input is an xarray Dataset on the drxe and rxi axes, with rate and cv
    variables in Hz and dimensionless units, respectively. Missing points are NaN.
    """
    coords = {
        axis: np.linspace(float(rate_map[axis].min()), float(rate_map[axis].max()), n_grid)
        for axis in ('drxe', 'rxi')
    }
    smoothed = xr.Dataset({
        name: _upsample_and_smooth(data, coords, sm_win / 3.5)
        for name, data in rate_map.data_vars.items()
    })
    segments = _find_contour(smoothed['rate'], target)
    if not segments:
        raise ValueError(f'{pop}: no contour at {target} Hz')

    points = np.concatenate(segments)
    index = len(points) // 2
    drxe, rxi = map(float, points[index])
    interpolate_cv = RegularGridInterpolator(
        (coords['rxi'], coords['drxe']),
        smoothed['cv'].transpose('rxi', 'drxe').values,
        bounds_error=False,
        fill_value=np.nan,
    )
    cv = float(interpolate_cv([(rxi, drxe)])[0])
    selection = {
        'x_sel': drxe,
        'y_sel': rxi,
        'id_sel': index,
        'cv_sel': cv,
        'par': {
            'pop': pop, 'r0': float(target), 'xname': 'drxe', 'yname': 'rxi',
            'k': 1, 'n_grid': n_grid, 'sm_win': sm_win,
        },
        'rxe_sel': float(calc_rxe(region, rxi, drxe)),
        'rxi_sel': rxi,
    }
    return selection, smoothed, segments


def write_selection(directory, selections, weights):
    """Write the notebook's model input CSV and per-population selection JSON."""
    rows = []
    for pop, selection in selections.items():
        rows.append({
            'pop': pop,
            'r0': selection['par']['r0'],
            'cv': np.round(selection['cv_sel'], 1),
            'rxe': np.round(selection['rxe_sel']),
            'rxi': np.round(selection['rxi_sel']),
            'wxe': np.round(weights[pop]['xe'], 4),
            'wxi': np.round(weights[pop]['xi'], 4),
            'xe_sec': 'soma',
            'xi_sec': 'soma',
        })
    directory.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(directory / 'rx_sel.csv')
    with (directory / 'rx_sel_info.json').open('w', encoding='utf-8') as file:
        json.dump(selections, file, indent=4)
