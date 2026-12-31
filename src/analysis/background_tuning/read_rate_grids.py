"""Read population firing-rate grids from the combined scan CSVs."""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .build_rate_grids import COARSE, FINE, HEADERS


ROOT = Path(__file__).resolve().parents[3]
REFERENCE_DIR = ROOT / 'data' / 'background_tuning'
DEFAULT_GRID_DIR = REFERENCE_DIR / 'firing_rate_grids'
OUTPUT_DIR = ROOT / 'demo_outputs' / 'background_tuning'
FINE_SIZE = 20


@dataclass
class RateGrid:
    """Store sorted x and y coordinates and firing rates indexed by [y, x]. """

    x: np.ndarray
    y: np.ndarray
    rates: np.ma.MaskedArray


def _make_grid(points, stage, label):
    """Arrange coordinate pairs on their axes and mask absent fine cells. """
    if stage == FINE:
        x = y = np.arange(FINE_SIZE)
    else:
        x, y = (np.unique(values) for values in zip(*points))
        if min(len(x), len(y)) < 2 or len(points) != len(x) * len(y):
            raise ValueError(f'{label}: expected a complete rectangular coarse grid')

    # Place observations by coordinate, independent of CSV row order
    rates = np.ma.masked_all((len(y), len(x)), dtype=float)
    for (x_value, y_value), rate in points.items():
        rates[y.searchsorted(y_value), x.searchsorted(x_value)] = rate
    return RateGrid(x, y, rates)


def read_rate_grids(stage, grid_dir=DEFAULT_GRID_DIR, *, group=None, pop_name=None):
    """Read a scan stage as grids keyed by group and population. """
    if stage not in HEADERS:
        raise ValueError(f'Unknown scan stage {stage!r}')
    path = Path(grid_dir) / f'{stage}.csv'
    x_name, y_name = HEADERS[stage][3:5]
    convert = int if stage == FINE else float
    points = {}

    # Collect each population's observations and validate them at the source row
    with path.open(encoding='utf-8-sig', newline='') as source:
        reader = csv.DictReader(source)
        if not set(HEADERS[stage]).issubset(reader.fieldnames or ()):
            raise ValueError(f'{path}: expected columns {", ".join(HEADERS[stage])}')
        for row in reader:
            row_group, pop = row['group'], row['pop_name']
            if (group is not None and row_group != group) or (pop_name is not None and pop != pop_name):
                continue
            label = f'{path}:{reader.line_num} ({row_group}/{pop})'
            try:
                x, y = convert(row[x_name]), convert(row[y_name])
                rate = float(row['rate'])
            except (TypeError, ValueError) as error:
                raise ValueError(f'{label}: invalid coordinate or firing rate') from error
            if stage == FINE and not (0 <= x < FINE_SIZE and 0 <= y < FINE_SIZE):
                raise ValueError(f'{label}: fine positions must be in 0-{FINE_SIZE - 1}')
            if not row_group or not pop or not np.isfinite([x, y, rate]).all():
                raise ValueError(f'{label}: expected a group, population and finite observations')
            population = points.setdefault((row_group, pop), {})
            if (x, y) in population:
                raise ValueError(f'{label}: duplicate coordinate {(x, y)}')
            population[x, y] = rate
    if not points:
        raise ValueError(f'{path}: no observations for group={group!r}, population={pop_name!r}')

    grids = {}
    for (row_group, pop), population in points.items():
        grids.setdefault(row_group, {})[pop] = _make_grid(population, stage, f'{path} ({row_group}/{pop})')
    return grids
