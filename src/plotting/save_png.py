"""Save a plot to an explicitly supplied directory."""

from pathlib import Path, PureWindowsPath


def save_png(fig, filename, output_dir):
    """Save a PNG basename in output_dir and return its path. """
    name = Path(filename)
    if (
        name.name != str(filename) or name.suffix.lower() != '.png'
        or PureWindowsPath(filename).name != name.name or ':' in name.name
    ):
        raise ValueError(f'filename must be a PNG basename under {output_dir}')
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / name
    fig.savefig(path, dpi=180)
    return path
