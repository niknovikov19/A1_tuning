"""Select paper panels and save them to the paper output directory."""

import argparse
from pathlib import Path

from matplotlib import pyplot as plt

from src.plotting.save_png import save_png


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'
OUTPUT_DIR = ROOT / 'demo_outputs' / 'paper_figures'


def save_figure(fig, filename):
    """Save a paper PNG and return its path. """
    return save_png(fig, filename, OUTPUT_DIR)


def panel_parser(panels, description):
    """Create a parser that selects one panel or defaults to all panels. """
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('panel', nargs='?', choices=tuple(panels))
    return parser


def render_panels(panels, selected):
    """Render the selected panel or all panels in order. """
    for name in (selected,) if selected else panels:
        fig, _ = panels[name]()
        try:
            print(save_figure(fig, f'{name}.png'))
        finally:
            plt.close(fig)


def run_panels(panels, description):
    """Run a figure command using its named panel functions. """
    args = panel_parser(panels, description).parse_args()
    render_panels(panels, args.panel)
