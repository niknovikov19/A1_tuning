"""Reproduce all paper panels or one panel by its PNG stem."""

from . import fig2, fig3, fig4, fig5, fig5_s1, fig5_s2, fig5_s3, fig6, fig6_s1, fig6_s2, fig6_s3
from ._cli import run_panels


def main():
    """Run the same panel functions used by the individual figure commands. """
    figures = (fig2, fig3, fig4, fig5, fig5_s1, fig5_s2, fig5_s3, fig6, fig6_s1, fig6_s2, fig6_s3)
    panels = {name: draw for figure in figures for name, draw in figure.PANELS.items()}
    run_panels(panels, __doc__)


if __name__ == '__main__':
    main()
