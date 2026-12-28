#!/usr/bin/env python3
"""Pack the selected A1 tuning records on HPC into a repo-relative tar.gz."""

import argparse
import os
import sys
import tarfile
import tempfile
from pathlib import Path


RESULTS_ROOT = Path('exp_results')
CODEX_RESULTS_ROOT = Path('../A1_OUinp_codex/exp_results')
SIM_OUTPUTS = Path('data/sim_outputs')
BACKGROUND = Path('batch_rxbkg_unconn_state1_mech1')
CONNECTED = Path('batch_rxbkg_state1_mech1')
FADE = CONNECTED / 'net_newsec_ee_fade_var_seed'
CTRL = CONNECTED / 'net_newsec_ctrl_var_seed'
SEEDS = CONNECTED / 'net_newsec_var_seed'
GRID = '2d_20x20_psp_0.5_xsec_soma_soma'
EXAMPLE_RUN = 'exp_a1_ee_fade_nseed_3_t_15.0_20.0_ictrl_wmult_0.25_ee_0.5'
EXAMPLE_DESTINATION = 'full_a1/ee_fading_corrected/20s_3seeds'

# Population group, coarse-run label, coarse limits in kHz, and saved fine jobs
SCAN_GROUPS = (
    ('it2', 'it2', '20.0_4.0', 400),
    ('it3', 'it3', '25.0_5.0', 391),
    ('it4', 'it4', '25.0_5.0', 378),
    ('it5', 'it5', '25.0_5.0', 366),
    ('it6', 'it6', '25.0_5.0', 372),
    ('ct', 'ct', '25.0_5.0', 376),
    ('pt5b', 'pt5b', '25.0_4.0', 349),
    ('pv', 'pv', '15.0_2.5', 335),
    ('som', 'som', '10.0_5.0', 346),
    ('vip', 'vip', '10.0_5.0', 296),
    ('ngf', 'ngf', '15.0_3.0', 384),
    ('tc_htc_tcm', 'tc_htc_tcm_ibkg_spkthr', '15.0_3.0', 393),
    ('ti_tim_ire_irem', 'ti_tim_ire_irem', '15.0_1.5', 400),
)

# Seeded runs with results already in A1_tuning, but only one saved cfg each
CFG_RUNS = (
    (FADE, 'exp_ctx_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5', 'cortex/unconnected'),
    (FADE, 'exp_ctx_ee_1_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5', 'cortex/recurrent'),
    (FADE, 'exp_ctx_ee_0_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5', 'cortex/ee_surrogate'),
    (FADE, 'exp_ctx_ee_fade_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5', 'cortex/ee_fading'),
    (FADE, 'exp_thal_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5', 'thalamus/unconnected'),
    (FADE, 'exp_thal_ee_1_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5', 'thalamus/recurrent_short'),
    (FADE, 'exp_thal_all_fade_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5', 'thalamus/fading'),
    (FADE, 'exp_irem_ti_0_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5', 'thalamus/frozen_irem_ti'),
    (FADE, 'exp_irem_ire_0_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5', 'thalamus/frozen_irem_ire'),
    (CTRL, 'exp_thal_nseed_15_t_200.0_220.0_wmult_0.25_ee_0.5', 'thalamus/recurrent_long'),
    (CTRL, 'exp_thal_nseed_15_t_200.0_220.0_kmu_0.005_ksigma_0.0_taur_100_taum_2500_'
           'tauu_100_tc0_10000_tlock_160000_ks_0.0001_ku_0.001_epsm_0.1_wmult_0.25_ee_0.5',
     'thalamus/individual_correction'),
    (CTRL, 'exp_thal_nseed_15_t_200.0_220.0_ictrl_wmult_0.25_ee_0.5', 'thalamus/median_correction'),
    (CTRL, 'exp_a1_ee_full_ictrl_0_nseed_15_t_10.0_15.0_wmult_0.25_ee_0.5', 'full_a1/recurrent'),
    (CTRL, 'exp_a1_full_nseed_15_t_10.0_15.0_ictrl_wmult_0.25_ee_0.5', 'full_a1/recurrent_corrected'),
    (CTRL, 'exp_a1_ee_0_ictrl_0_nseed_15_t_10.0_15.0_wmult_0.25_ee_0.5', 'full_a1/ee_surrogate'),
    (CTRL, 'exp_a1_ee_0_nseed_15_t_10.0_15.0_ictrl_wmult_0.25_ee_0.5', 'full_a1/ee_surrogate_corrected'),
    (CTRL, 'exp_a1_ee_fade_ictrl_0_nseed_15_t_10.0_15.0_wmult_0.25_ee_0.5', 'full_a1/ee_fading'),
    (CTRL, 'exp_a1_ee_fade_nseed_15_t_10.0_15.0_ictrl_wmult_0.25_ee_0.5',
     'full_a1/ee_fading_corrected/15s_15seeds'),
    (SEEDS, 'exp_a1_ee_fade_nseed_15_t_15.0_20.0_ictrl_wmult_0.25_ee_0.5',
     'full_a1/ee_fading_corrected/20s_15seeds'),
)


def collect_files(results_root, codex_results_root):
    """Validate expected jobs and map source paths to archive members."""
    files = []
    errors = []

    def add_run(run, destination, expected_count, *, include_results=False, seed_jobs=None):
        """Collect one or both per-job JSON folders for a run."""
        try:
            cfg = job_files(run / 'cfg', 'cfg_', expected_count, seed_jobs)
            folders = [('cfg', cfg)]
            if include_results:
                results = job_files(run / 'results', 'result_', expected_count, seed_jobs)
                if cfg.keys() != results.keys():
                    raise ValueError(f'{run}: cfg and results contain different jobs')
                folders.append(('results', results))
        except (OSError, ValueError) as error:
            errors.append(str(error))
            return

        for folder, jobs in folders:
            target = SIM_OUTPUTS / destination / folder
            print(f'{len(jobs):4}  {run / folder} -> {target.as_posix()}')
            files.extend((path, target / path.name) for path in jobs.values())

    # Only the two per-job JSON folders from each of the 26 grid runs
    coarse = results_root / BACKGROUND / 'pops_inpsur_newsec_var_rxe_rxi' / GRID
    fine = results_root / BACKGROUND / 'pops_inpsur_newsec_var_drxe_rxi' / GRID
    for group, label, limits, fine_jobs in SCAN_GROUPS:
        coarse_run = (f'exp_{label}_wx_psp_0.5_sz_20_20_rxmax_{limits}_rxmin_1_1_'
                      't_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma')
        fine_run = f'exp_{group}_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma'
        add_run(coarse / coarse_run, f'background_tuning/coarse_scan/{group}', 400, include_results=True)
        add_run(fine / fine_run, f'background_tuning/fine_scan/{group}', fine_jobs, include_results=True)

    # The 20 existing cohorts contribute their full cfg folders
    seed_jobs = {f'{job:05d}_seed_{1000 + job}.json' for job in range(15)}
    for batch, run, destination in CFG_RUNS:
        add_run(results_root / batch / run, destination, 15, seed_jobs=seed_jobs)
    example_run = results_root / SEEDS / EXAMPLE_RUN
    example_jobs = {f'{job:05d}_seed_{1000 + job}.json' for job in range(3)}
    add_run(example_run, EXAMPLE_DESTINATION, 3, seed_jobs=example_jobs)

    # Two newly imported S1 cohorts and the separate Fig. 2E cohort
    for label, destination in (('ti_fade_r2', 'irem_ti_fading'), ('ire_fade', 'irem_ire_fading')):
        run = f'exp_thal_irem_{label}_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5'
        add_run(codex_results_root / FADE / run, f'thalamus/{destination}', 15,
                include_results=True, seed_jobs=seed_jobs)
    fig2e = (results_root / BACKGROUND / 'net_newsec_var_seed' /
             'exp_ctx_unconn_nseed_15_t_6.0_10.0_wmult_0.25_ee_0.5')
    add_run(fig2e, 'cortex/unconnected_6s_10s', 14, include_results=True,
            seed_jobs=seed_jobs - {'00003_seed_1003.json'})

    if errors:
        raise ValueError('\n'.join(errors))
    return files


def job_files(folder, prefix, expected_count, seed_jobs):
    """Index nonempty regular JSON files by job suffix."""
    jobs = {}
    with os.scandir(folder) as entries:
        for entry in sorted(entries, key=lambda item: item.name):
            if entry.name.startswith(prefix) and entry.name.endswith('.json'):
                if not entry.is_file(follow_symlinks=False) or not entry.stat().st_size:
                    raise ValueError(f'{entry.path}: expected a nonempty regular JSON file')
                jobs[entry.name[len(prefix):]] = Path(entry.path)
    if seed_jobs is not None and jobs.keys() != seed_jobs:
        missing = [prefix + job for job in sorted(seed_jobs - jobs.keys())]
        unexpected = [prefix + job for job in sorted(jobs.keys() - seed_jobs)]
        raise ValueError(f'{folder}: missing {missing}, unexpected {unexpected}')
    if len(jobs) != expected_count:
        raise ValueError(f'{folder}: expected {expected_count} JSONs, found {len(jobs)}')
    return jobs


def main():
    """Check sources and publish a completed archive without overwriting one."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results-root', type=Path, default=RESULTS_ROOT,
                        help='historical results directory (default: %(default)s)')
    parser.add_argument('--codex-results-root', type=Path, default=CODEX_RESULTS_ROOT,
                        help='results directory for the two later S1 runs (default: %(default)s)')
    parser.add_argument('--output', type=Path, default=Path('a1_tuning_hpc_data.tar.gz'))
    parser.add_argument('--check', action='store_true', help='list and validate paths without reading payloads')
    args = parser.parse_args()

    files = collect_files(args.results_root, args.codex_results_root)
    nbytes = sum(path.stat().st_size for path, _ in files)
    print(f'{len(files):,} JSON files ({nbytes / 2**20:.1f} MiB)')
    if args.check:
        return

    output = args.output.absolute()
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    # Build beside the destination so the final file appears only after success.
    with tempfile.TemporaryDirectory(dir=output.parent) as staging:
        temporary = Path(staging) / output.name
        with tarfile.open(temporary, 'w:gz', compresslevel=3) as archive:
            for source, destination in files:
                archive.add(source, arcname=destination.as_posix(), recursive=False)
        os.link(temporary, output)
    print(f'Created {output} ({output.stat().st_size / 2**20:.1f} MiB)')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
