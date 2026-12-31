"""Reproduce fitted regions and background input rates for all populations."""

import argparse
import json
from pathlib import Path

from src.analysis.batch_json import TARGET_CSV, read_targets, write_csv
from src.analysis.background_tuning.fit_regions import fit_regions, read_fit_params
from src.analysis.background_tuning.read_rate_grids import (
    COARSE, DEFAULT_GRID_DIR, FINE, ROOT, read_rate_grids,
)
from src.analysis.background_tuning.select_rates import select_rates
from src.analysis.plot_style import THAL_POPS


def fine_grid_smoothing_window(pop_name):
    """Return the study's fine-grid Gaussian window for this population. """
    return 41 if pop_name in THAL_POPS else 21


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


def main():
    """Write the group region JSONs and the complete rate-only CSV. """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--grid-dir', type=Path, default=DEFAULT_GRID_DIR,
                        help='directory containing coarse_scan.csv and fine_scan.csv')
    args = parser.parse_args()
    try:
        fits, rows = fit_regions_and_select_rates(args.grid_dir)
        fit_dir = ROOT / 'demo_outputs' / 'data' / 'background_tuning' / 'fine_scan_regions'
        fit_dir.mkdir(parents=True, exist_ok=True)
        for group, fit in fits.items():
            path = fit_dir / f'regions_{group}.json'
            path.write_text(json.dumps(fit, indent=4, allow_nan=False) + '\n', encoding='utf-8')
            print(path)
        path = fit_dir.parent / 'selected_input_rates' / 'selected_rates.csv'
        write_csv(path, ('group', 'pop_name', 'target_rate', 'rxe', 'rxi'), rows)
        print(path)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
