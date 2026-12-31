"""Reproduce Figure 6—figure supplement 2, cortical excitatory and thalamic rates."""

from ._cli import run_panels
from ._full_a1_spikes import draw_rate_groups


EXC_POPS = ('IT2', 'IT3', 'ITP4', 'ITS4', 'IT5A', 'CT5A', 'IT5B', 'CT5B', 'PT5B', 'IT6', 'CT6')
THAL_TRACE_POPS = ('TC', 'HTC', 'TCM', 'TI', 'IRE', 'TIM', 'IREM')


def fig6_s2(spikes=None):
    """Draw the cortical excitatory and thalamic rate traces. """
    cortical_offsets = [i * -2.65 for i in range(len(EXC_POPS))]
    thalamic_offsets = (0, -7.5, -24.5, -36.5, -49, -58, -66)
    groups = (
        (EXC_POPS, cortical_offsets, (-28.5, 1.7), 1),
        (THAL_TRACE_POPS, thalamic_offsets, (-74, 8.3), 5),
    )
    return draw_rate_groups(spikes, groups, (1.8, 1), height=9.8)


PANELS = {'fig6_s2': fig6_s2}


if __name__ == '__main__':
    run_panels(PANELS, __doc__)
