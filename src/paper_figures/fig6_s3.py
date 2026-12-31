"""Reproduce Figure 6—figure supplement 3, cortical inhibitory rates."""

from src.plotting.style import NGF_POPS, PV_POPS, SOM_POPS

from ._cli import run_panels
from ._full_a1_spikes import draw_rate_groups


def fig6_s3(spikes=None):
    """Draw the cortical inhibitory rate traces. """
    pv_vip = PV_POPS + ('VIP2', 'VIP3')
    ngf_som = NGF_POPS + SOM_POPS
    groups = (
        (pv_vip, range(0, -20 * len(pv_vip), -20), (-155, 44), 10),
        (ngf_som, range(0, -10 * len(ngf_som), -10), (-128, 11), 5),
    )
    return draw_rate_groups(spikes, groups, (0.62, 1), height=11)


PANELS = {'fig6_s3': fig6_s3}


if __name__ == '__main__':
    run_panels(PANELS, __doc__)
