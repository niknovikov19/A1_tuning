"""Reproduce fitted regions and background input rates for all populations."""

import argparse
import json
from pathlib import Path

from src.analysis.batch_json import write_csv
from src.analysis.background_tuning.fit_regions_and_select_rates import fit_regions_and_select_rates
from src.analysis.background_tuning.read_rate_grids import DEFAULT_GRID_DIR, ROOT


def main():
    """Write the group region JSONs and the complete rate-only CSV. """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--grid-dir', type=Path, default=DEFAULT_GRID_DIR,
                        help='directory containing coarse_scan.csv and fine_scan.csv')
    parser.add_argument('--output-root', type=Path, default=ROOT / 'demo_outputs' / 'data',
                        help='root for regenerated background datasets (default: %(default)s)')
    args = parser.parse_args()
    try:
        fits, rows = fit_regions_and_select_rates(args.grid_dir)
        fit_dir = args.output_root / 'background_tuning' / 'fine_scan_regions'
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
