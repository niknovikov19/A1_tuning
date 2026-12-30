"""Read portable spike tables and calculate raster coordinates and population rates."""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d


BIN_S = 0.005


@dataclass
class PopulationSpikes:
    """Store a population's cell GIDs and its recorded events. """

    cell_gids: np.ndarray
    spike_gids: np.ndarray
    time_ms: np.ndarray


def read_spikes(directory):
    """Read the event and cell tables into a mapping of population names to spikes. """
    directory = Path(directory)
    cells = {}
    with (directory / 'cells.csv').open(newline='', encoding='utf-8') as source:
        for row in csv.DictReader(source):
            gid = int(row['gid'])
            pop_name = row['pop_name']
            if not pop_name or gid in cells:
                raise ValueError(f'{source.name}: missing population or duplicate GID {gid}')
            cells[gid] = pop_name
        if not cells:
            raise ValueError(f'{source.name}: no cells found')

    # Resolve each integer event GID against the full cell list
    cell_gids = np.array(sorted(cells), dtype=np.int64)
    cell_pops = np.array([cells[gid] for gid in cell_gids])
    path = directory / 'events.csv.gz'
    events = np.loadtxt(path, delimiter=',', skiprows=1, dtype=[('time_ms', 'f8'), ('gid', 'i8')],
                        ndmin=1)
    rows = np.searchsorted(cell_gids, events['gid'])
    if np.any(rows == len(cell_gids)) or np.any(cell_gids[rows] != events['gid']):
        raise ValueError(f'{path}: found a spike GID outside the cell table')
    if not np.isfinite(events['time_ms']).all():
        raise ValueError(f'{path}: found a non-finite spike time')

    # Keep every listed cell in its population, including cells with no spikes
    event_pops = cell_pops[rows]
    populations = {}
    for name in dict.fromkeys(cell_pops):
        selected = events[event_pops == name]
        populations[name] = PopulationSpikes(
            cell_gids[cell_pops == name], selected['gid'], selected['time_ms'],
        )
    return populations


def raster_points(population, time_range_s):
    """Return spike times in seconds and zero-based cell rows for an inclusive window. """
    start, end = time_range_s
    times_s = population.time_ms / 1000
    in_view = (times_s >= start) & (times_s <= end)
    rows = np.searchsorted(population.cell_gids, population.spike_gids[in_view])
    return times_s[in_view], rows


def population_rate(population, duration_s, *, smooth=True):
    """Return full-recording sample times in seconds and per-cell rates in Hz. """
    # Match the historical reader and use left edges as sample times
    n_bins = int(duration_s / BIN_S)
    times_s = np.round(population.time_ms / 1000, decimals=6)
    indices = np.floor(times_s / BIN_S).astype(np.int64)
    indices = indices[(0 <= indices) & (indices < n_bins)]
    counts = np.bincount(indices, minlength=n_bins)
    rates = counts / (BIN_S * len(population.cell_gids))

    # One 5 ms Gaussian sigma spans one bin, with reflected recording edges
    if smooth:
        rates = gaussian_filter1d(rates, sigma=1, mode='reflect', truncate=4)
    return np.arange(n_bins) * BIN_S, rates
