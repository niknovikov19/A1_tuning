"""Compute fitted regions and selected background input rates for all populations."""

from src.analysis.batch_json import TARGET_CSV, read_targets

from .fit_regions import fit_regions, read_fit_params
from .read_rate_grids import COARSE, DEFAULT_GRID_DIR, FINE, read_rate_grids
from .select_rates import fine_grid_smoothing_window, select_rates


def fit_regions_and_select_rates(grid_dir=DEFAULT_GRID_DIR):
    """Compute all regions and sorted selection rows in memory. """
    coarse = read_rate_grids(COARSE, grid_dir)
    fine = read_rate_grids(FINE, grid_dir)
    targets = read_targets(TARGET_CSV)

    # Check the paired stages against each other and the shared population targets
    coarse_pairs = {(group, pop) for group, grids in coarse.items() for pop in grids}
    fine_pairs = {(group, pop) for group, grids in fine.items() for pop in grids}
    for group, pop in sorted(coarse_pairs ^ fine_pairs):
        missing_stage = FINE if (group, pop) in coarse_pairs else COARSE
        raise ValueError(f'{group}/{pop}: missing observations in {missing_stage}')
    populations = {pop for _, pop in coarse_pairs}
    if len(populations) != len(coarse_pairs):
        raise ValueError('A population appears in multiple scan groups')
    if populations != targets.keys():
        missing = ', '.join(sorted(targets.keys() - populations))
        unexpected = ', '.join(sorted(populations - targets.keys()))
        raise ValueError(f'Scan populations differ from targets (missing: {missing}; unexpected: {unexpected})')

    # Complete every calculation before publishing any outputs
    fits, rows = {}, []
    for group, grids in sorted(coarse.items()):
        fits[group] = fit_regions(group, grids, read_fit_params(group))
        regions = fits[group]['regions']
        for pop in sorted(grids):
            if pop not in regions:
                raise ValueError(f'{group}/{pop}: missing population in fit settings')
            target = targets[pop]
            try:
                result = select_rates(fine[group][pop], regions[pop], target, sm_win=fine_grid_smoothing_window(pop))
            except ValueError as error:
                raise ValueError(f'{group}/{pop}: {error}') from error
            rows.append((group, pop, target, round(result.rxe), round(result.rxi)))
    return fits, rows
