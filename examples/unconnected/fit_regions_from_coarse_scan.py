"""Fit fine-scan regions for IT5 and thalamic relay populations from coarse firing-rate maps."""

import argparse
import json
from pathlib import Path

import pandas as pd

from analysis.background_tuning.archive import archive_path
from analysis.background_tuning.fit_regions import fit_regions, load_coarse_maps


ROOT = Path(__file__).resolve().parents[2]
SAVED = ROOT / 'saved_results' / 'background_tuning'
REFERENCES = SAVED / 'fit_regions'
OUTPUT = ROOT / 'exp_results' / 'background_tuning' / 'fit_regions'
GROUPS = ('it5', 'tc_htc_tcm')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive-root', type=Path, help='Read the original coarse runs under this root.')
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()

    outputs = {}
    for group in GROUPS:
        filename = f'regions_{group}.json'
        reference = json.loads((REFERENCES / filename).read_text(encoding='utf-8'))
        params = reference['params']
        if args.archive_root is None:
            samples = pd.read_csv(SAVED / 'coarse_scan' / f'coarse_{group}_rates.csv', float_precision='round_trip')
            grid = samples.set_index(['rxe', 'rxi'], verify_integrity=True)[params['pops']]
            rates = grid.sort_index().to_xarray().to_array(dim='pop')
        else:
            run = archive_path('coarse_scan', group, root=args.archive_root)
            rates = load_coarse_maps(run, params['pops'])

        result = fit_regions(rates, params)
        for pop, region in result['regions'].items():
            expected = reference['regions'][pop]
            if region != expected:
                raise ValueError(f'{pop}: fitted {region}, expected {expected}')
        outputs[filename] = result

    args.output.mkdir(parents=True, exist_ok=True)
    for filename, result in outputs.items():
        (args.output / filename).write_text(json.dumps(result, indent=4) + '\n', encoding='utf-8')
        print(f"Verified {', '.join(result['regions'])} against {filename}")


if __name__ == '__main__':
    main()
