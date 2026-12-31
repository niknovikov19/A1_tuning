"""Save the background-tuning example PNGs."""

from pathlib import Path, PureWindowsPath

from src.analysis.background_tuning.read_rate_grids import ROOT


OUTPUT_DIR = ROOT / 'demo_outputs' / 'background_tuning'


def save_figure(fig, filename, *, subdir='pop_figs'):
    """Save a PNG basename under demo_outputs/background_tuning and return its path. """
    if subdir not in ('fig2_bc', 'pop_figs'):
        raise ValueError('Expected fig2_bc or pop_figs as the output subdirectory')
    name = Path(filename)
    if (
        name.name != str(filename) or name.suffix.lower() != '.png'
        or PureWindowsPath(filename).name != name.name or ':' in name.name
    ):
        raise ValueError('filename must be a PNG basename under demo_outputs/background_tuning')
    output_dir = OUTPUT_DIR / subdir
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / name
    fig.savefig(path, dpi=180)
    return path
