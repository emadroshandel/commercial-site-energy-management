"""Wind turbine power curve (paper, Eq. 1)."""

import numpy as np


def turbine_output(speed, turbine):
    """Electrical output of ONE turbine in kW for an array of wind speeds.

    `speed` must be the wind speed at hub height.
    """
    speed = np.asarray(speed, dtype=float)
    ramp = ((speed - turbine.cut_in) / (turbine.rated_speed - turbine.cut_in)) ** 3
    fraction = np.select(
        [
            (speed < turbine.cut_in) | (speed > turbine.cut_out),  # stopped
            speed < turbine.rated_speed,                           # cubic region
        ],
        [0.0, ramp],
        default=1.0,                                               # rated output
    )
    return turbine.efficiency * turbine.rated_kw * fraction
