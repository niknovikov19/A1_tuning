"""Generate the four supplementary manuscript tables from reference data."""

import argparse
from pathlib import Path

from src.analysis.batch_json import write_csv
from src.analysis.statistics import (
    current_statistics, rate_error_statistics, search_region_parameters,
)


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'
OUTPUT_DIR = ROOT / 'demo_outputs' / 'paper_tables'
BACKGROUND_DIR = DATA / 'background_tuning'

S4_POPS = ('TC', 'HTC', 'TCM', 'TI', 'TIM', 'IRE', 'IREM')
S5_POPS = (
    'IT2', 'IT3', 'ITP4', 'ITS4', 'IT5A', 'CT5A', 'IT5B', 'CT5B', 'PT5B', 'IT6', 'CT6',
    'PV2', 'PV3', 'PV4', 'PV5A', 'PV5B', 'PV6', 'SOM2', 'SOM3', 'SOM4', 'SOM5A', 'SOM5B', 'SOM6',
    'VIP2', 'VIP3', 'VIP4', 'VIP5A', 'VIP5B', 'VIP6', 'NGF1', 'NGF2', 'NGF3', 'NGF4', 'NGF5A', 'NGF5B', 'NGF6',
)
S6_POPS = ('TC', 'HTC', 'TI', 'IRE', 'TCM', 'TIM', 'IREM')
S7_POPS = (
    'CT5A', 'CT5B', 'CT6', 'IT2', 'IT3', 'ITP4', 'ITS4', 'IT5A', 'IT5B', 'IT6',
    'NGF1', 'NGF2', 'NGF3', 'NGF4', 'NGF5A', 'NGF5B', 'NGF6', 'PT5B',
    'PV2', 'PV3', 'PV4', 'PV5A', 'PV5B', 'PV6', 'SOM2', 'SOM3', 'SOM4', 'SOM5A', 'SOM5B', 'SOM6',
    'TC', 'HTC', 'TCM', 'TI', 'TIM', 'IRE', 'IREM', 'VIP2', 'VIP3', 'VIP4', 'VIP5A', 'VIP5B', 'VIP6',
)

FULL_A1 = ('full_a1', DATA / 'full_a1' / 'firing_rates.csv', 'exp_ee_fading_corrected_20s_15seeds', (15, 20))


def save_table(path, header, rows):
    """Write one validated table and return its path. """
    write_csv(path, header, rows)
    return path


def table_s4():
    """Write Table S4 for thalamic current corrections in nA. """
    header = ('pop_name', 'median_nA', 'mean_nA', 'sd_nA')
    rows = current_statistics(DATA / 'thalamus' / 'exp_feedback_correction' / 'input_corrections.json', S4_POPS)
    return save_table(OUTPUT_DIR / 'table_s4.csv', header, rows)


def _write_error_table(filename, conditions, populations):
    """Write the common firing-rate error layout for Tables S5 and S6. """
    header = ['pop_name', 'target_rate_hz']
    selections = []
    for prefix, path, run, window in conditions:
        header.extend((f'{prefix}_mean_error_hz', f'{prefix}_sd_error_hz'))
        selections.append((path, run, window))
    rows = rate_error_statistics(selections, populations)
    return save_table(OUTPUT_DIR / filename, header, rows)


def table_s5():
    """Write Table S5 for cortical firing-rate errors. """
    cortex = DATA / 'cortex' / 'firing_rates.csv'
    conditions = (
        ('original', cortex, 'exp_connected', (7, 10)),
        ('all_surr', cortex, 'exp_unconnected', (7, 10)),
        ('ee_surr', cortex, 'exp_ee_surrogate', (7, 10)),
        ('ee_faded', cortex, 'exp_ee_fading', (7, 10)),
        FULL_A1,
    )
    return _write_error_table('table_s5.csv', conditions, S5_POPS)


def table_s6():
    """Write Table S6 for thalamic firing-rate errors. """
    thalamus = DATA / 'thalamus' / 'firing_rates.csv'
    conditions = (
        ('original', thalamus, 'exp_connected_220s', (200, 220)),
        ('all_surr', thalamus, 'exp_unconnected', (7, 10)),
        ('corr_trial', thalamus, 'exp_feedback_correction', (200, 220)),
        ('corr_median', thalamus, 'exp_static_correction', (200, 220)),
        FULL_A1,
    )
    return _write_error_table('table_s6.csv', conditions, S6_POPS)


def table_s7():
    """Write Table S7 for population-specific background search regions. """
    header = (
        'pop_name', 'rxe_max_khz', 'rxi_max_khz', 'rxe_c_khz', 'rxi_c_khz',
        'drxe_khz', 'drxi_khz', 'slope', 'r_high_hz', 'alpha', 'beta',
    )
    coarse = BACKGROUND_DIR / 'firing_rate_grids' / 'coarse_scan.csv'
    rows = search_region_parameters(coarse, BACKGROUND_DIR / 'fine_scan_regions', S7_POPS)
    return save_table(OUTPUT_DIR / 'table_s7.csv', header, rows)


def main():
    """Generate all supplementary tables or the selected one. """
    builders = {'s4': table_s4, 's5': table_s5, 's6': table_s6, 's7': table_s7}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table', nargs='?', choices=builders, help='table to generate (default: all four)')
    args = parser.parse_args()
    selected = (args.table,) if args.table else builders
    for name in selected:
        try:
            path = builders[name]()
        except (OSError, ValueError) as error:
            parser.exit(1, f'{name}: {error}\n')
        print(path)


if __name__ == '__main__':
    main()
