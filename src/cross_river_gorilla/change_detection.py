"""Describe changes in JRC annual class assignments on common valid support."""

import numpy as np


EVENTS = {
    0: "Same annual class",
    1: "Degradation (1 to 2)",
    2: "Deforestation (1, 2 or 4 to 3)",
    3: "Post-deforestation regrowth (3 to 4)",
    4: "Other land cover to regrowth (6 to 4)",
    5: "Other class transition",
}
MISSING = 255


def classify_events(previous, current, valid):
    """Map class transitions; events are observations of the product, not dated field events."""
    if previous.shape != current.shape or current.shape != valid.shape:
        raise ValueError("Event inputs must be on the same grid")
    events = np.full(previous.shape, MISSING, dtype=np.uint8)
    comparable = valid & (previous != 0) & (current != 0)
    events[comparable] = np.where(previous[comparable] == current[comparable], 0, 5)
    events[comparable & (previous == 1) & (current == 2)] = 1
    events[comparable & np.isin(previous, (1, 2, 4)) & (current == 3)] = 2
    events[comparable & (previous == 3) & (current == 4)] = 3
    events[comparable & (previous == 6) & (current == 4)] = 4
    return events
