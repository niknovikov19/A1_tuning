"""Replay the archived IT5A rate selection from the saved fine-scan grid."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from analysis.background_tuning.select_rates import map_from_grid, select_rates, write_selection
from exp_configs.background_tuning.fine_scan.batch_params import N_DRXE, N_RXI


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONFIGS = ROOT / 'exp_configs' / 'background_tuning'
FINE_SCAN = CONFIGS / 'fine_scan'
OUTPUT = ROOT / 'exp_results' / 'background_tuning' / 'select_rates' / 'it5a'
POPULATION = 'IT5A'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()

    data = HERE / 'data'
    samples = pd.read_csv(data / 'it5a_grid.csv', float_precision='round_trip')
    grid = samples.set_index(['drxe_pos', 'rxi_pos'])[['rate', 'cv', 'vavg']].to_xarray()
    region = json.loads((FINE_SCAN / 'regions' / 'regions_it5.json').read_text(encoding='utf-8'))
    region = region['regions'][POPULATION]
    rate_map = map_from_grid(grid, region, n_drxe=N_DRXE, n_rxi=N_RXI)
    targets = pd.read_csv(FINE_SCAN / 'target_state_1.csv').set_index('pop_name')
    selection, _, _ = select_rates(
        rate_map, region, POPULATION, targets.at[POPULATION, 'target_rate'], sm_win=21,
    )

    reference = json.loads((data / 'archived_selection.json').read_text(encoding='utf-8'))
    if selection['id_sel'] != reference['id_sel'] or selection['par'] != reference['par']:
        raise ValueError('Selection settings or contour vertex index differ from the archive')
    fields = ['x_sel', 'y_sel', 'cv_sel', 'rxe_sel', 'rxi_sel']
    np.testing.assert_allclose(
        [selection[key] for key in fields], [reference[key] for key in fields],
        rtol=0, atol=1e-8,
    )

    weights_path = FINE_SCAN / 'wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json'
    weights = json.loads(weights_path.read_text(encoding='utf-8'))['wx_target']
    write_selection(args.output, {POPULATION: selection}, weights)

    model_path = CONFIGS / 'validation' / 'rx_bkg_mid_sm_ctx21_thal41.csv'
    model = pd.read_csv(model_path, index_col=0).set_index('pop')
    replay = pd.read_csv(args.output / 'rx_sel.csv', index_col=0).set_index('pop')
    pd.testing.assert_series_equal(replay.loc[POPULATION], model.loc[POPULATION], check_exact=True)
    rxe, rxi = replay.loc[POPULATION, ['rxe', 'rxi']]
    print(f'{POPULATION}: rxe={rxe:.0f} Hz, rxi={rxi:.0f} Hz')
    print(f'Saved and verified rx_sel.csv and rx_sel_info.json in {args.output}')


if __name__ == '__main__':
    main()
