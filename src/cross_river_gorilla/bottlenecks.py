"""Width persistence of side-connected forest on the native JRC raster."""

from dataclasses import dataclass
from itertools import combinations

import numpy as np
from scipy.ndimage import distance_transform_cdt, generate_binary_structure, label
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra


SIDE_NEIGHBOURS = generate_binary_structure(2, 1)


def square_width(forest):
    """Side in cells of the largest centred forest square; zero off forest."""
    distance = distance_transform_cdt(np.pad(forest, 1, constant_values=False), metric="chessboard")
    return np.maximum(2 * distance[1:-1, 1:-1] - 1, 0)


def _site_labels(labels, mask):
    ids = np.unique(labels[mask])
    return ids[ids != 0]


@dataclass(frozen=True)
class WidthState:
    contacts: dict
    connected: dict


def width_persistence(widths, sites, thresholds, *, refine=True):
    """Label nested erosions and optionally find each pair's exact largest odd width."""
    if not thresholds or any(w < 1 or w % 2 != 1 for w in thresholds):
        raise ValueError("Width thresholds must be positive and odd")

    pairs = tuple(combinations(sites, 2))
    cache = {}

    def state(minimum):
        if minimum not in cache:
            retained = widths >= minimum
            labels, _ = label(retained, structure=SIDE_NEIGHBOURS)
            by_site = {name: _site_labels(labels, mask) for name, mask in sites.items()}
            cache[minimum] = WidthState(
                {name: int(np.count_nonzero(retained & mask)) for name, mask in sites.items()},
                {pair: bool(np.intersect1d(by_site[pair[0]], by_site[pair[1]], assume_unique=True).size)
                 for pair in pairs},
            )
        return cache[minimum]

    scheduled = {minimum: state(minimum) for minimum in thresholds}
    largest = {}
    if refine:
        for pair in pairs:
            # Convert odd widths (1, 3, 5, ...) to consecutive ranks (1, 2, 3, ...).
            low = max(((w + 1) // 2 for w in scheduled if scheduled[w].connected[pair]), default=0)
            high = min(((w + 1) // 2 for w in scheduled if not scheduled[w].connected[pair]),
                       default=(int(widths.max()) + 1) // 2 + 1)
            while high - low > 1:
                mid = (low + high) // 2
                if state(2 * mid - 1).connected[pair]:
                    low = mid
                else:
                    high = mid
            largest[pair] = 2 * low - 1 if low else 0
    return scheduled, largest


def _shortest_path(allowed, start, end):
    """Shortest four-neighbour route between two sets of eligible cells."""
    flat = np.flatnonzero(allowed)
    ids = np.full(allowed.shape, -1, dtype=np.int32)
    ids[allowed] = np.arange(len(flat), dtype=np.int32)

    left, right = ids[:, :-1], ids[:, 1:]
    top, bottom = ids[:-1, :], ids[1:, :]
    horizontal = (left >= 0) & (right >= 0)
    vertical = (top >= 0) & (bottom >= 0)
    heads = np.concatenate([left[horizontal], top[vertical]])
    tails = np.concatenate([right[horizontal], bottom[vertical]])
    graph = csr_matrix((np.ones(2 * len(heads), dtype=np.uint8),
                        (np.r_[heads, tails], np.r_[tails, heads])), shape=(len(flat), len(flat)))

    distances, predecessors, _ = dijkstra(
        graph, indices=ids[start & allowed], min_only=True, unweighted=True, return_predecessors=True,
    )
    targets = ids[end & allowed]
    target = targets[np.argmin(distances[targets])]
    if not np.isfinite(distances[target]):
        raise ValueError("The selected width component did not connect its site contacts")
    path = []
    while target >= 0:
        path.append(target)
        target = predecessors[target]
    return np.column_stack(np.unravel_index(flat[path[::-1]], allowed.shape))


@dataclass(frozen=True)
class LimitingRoute:
    cells: np.ndarray
    wider_contact_a: bool
    wider_contact_b: bool
    sections: tuple


def limiting_route(widths, site_a, site_b, maximum):
    """Pinpoint limiting runs on a representative route at a pair's greatest width.

    Prefer a shared component containing wider contacts at both sites. Otherwise
    prefer more wider contacts, then a larger shared component. A narrow run
    must join different wider components or touch an endpoint of the path.
    """
    if maximum < 1:
        raise ValueError("No route to locate at zero width")
    labels, _ = label(widths >= maximum, structure=SIDE_NEIGHBOURS)
    shared = np.intersect1d(_site_labels(labels, site_a), _site_labels(labels, site_b), assume_unique=True)
    if not shared.size:
        raise ValueError("The pair is disconnected at the supplied width")

    wide = widths >= maximum + 2
    from_wide = np.isin(shared, _site_labels(labels, site_a & wide))
    to_wide = np.isin(shared, _site_labels(labels, site_b & wide))
    size = np.bincount(labels.ravel())[shared]
    most_wider_contacts = from_wide.astype(int) + to_wide
    best = int(np.lexsort((size, most_wider_contacts))[-1])
    allowed = labels == shared[best]
    a_wide, b_wide = bool(from_wide[best]), bool(to_wide[best])
    start = site_a & wide if a_wide else site_a
    end = site_b & wide if b_wide else site_b
    route = _shortest_path(allowed, start, end)

    stronger_labels, _ = label(allowed & wide, structure=SIDE_NEIGHBOURS)
    strength = stronger_labels[tuple(route.T)]
    narrow = np.flatnonzero(strength == 0)
    sections = []
    for run in np.split(narrow, np.flatnonzero(np.diff(narrow) > 1) + 1):
        if not len(run):
            raise ValueError("The representative route survived the next width increment")
        left, right = run[0], run[-1]
        if left == 0 or right == len(route) - 1:
            sections.append(("site contact", route[run]))
        elif strength[left - 1] != strength[right + 1]:
            sections.append(("between wider components", route[run]))
    if not sections:
        raise ValueError("No limiting section on a route at its maximum width")
    return LimitingRoute(route, a_wide, b_wide, tuple(sections))
