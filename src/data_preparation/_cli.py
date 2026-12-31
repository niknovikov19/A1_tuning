"""Common options for rebuilding the reference datasets."""

import argparse
from pathlib import Path


def output_parser(description):
    """Create the common command-line interface for the CSV builders."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--sim-outputs', type=Path, default=Path('data/sim_outputs_raw'),
                        help='root of the extracted JSON tree (default: %(default)s)')
    parser.add_argument('--output-root', type=Path, default=Path('demo_outputs/data'),
                        help='root for generated CSVs (default: %(default)s). Use data to replace reference CSVs.')
    return parser
