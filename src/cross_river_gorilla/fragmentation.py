"""Measure native-grid forest patches and internal forest/nonforest edges."""

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import generate_binary_structure, label


@dataclass
class Patches:
    labels: np.ndarray
    area_m2: np.ndarray  # Indexed by patch ID; ID 0 is background.
    edge_m: np.ndarray  # Internal forest/nonforest edge by patch ID.

    def retained(self, minimum_ha):
        keep = self.area_m2 >= minimum_ha * 1e4
        keep[0] = False
        return keep


def measure_patches(forest, valid, areas, faces, neighbours):
    """Label components; count only faces separating forest from valid nonforest."""
    if forest.shape != valid.shape or valid.shape != areas.shape or neighbours not in (4, 8):
        raise ValueError("Expected aligned grids and a 4- or 8-neighbour rule")
    labels, count = label(forest & valid, structure=generate_binary_structure(2, 1 if neighbours == 4 else 2))
    measured = labels > 0
    area = np.bincount(labels[measured], weights=areas[measured], minlength=count + 1)

    horizontal, vertical = faces
    edges = np.zeros(count + 1)
    for a, b, usable, lengths in (
        (labels[:, :-1], labels[:, 1:], valid[:, :-1] & valid[:, 1:], vertical[:, None]),
        (labels[:-1, :], labels[1:, :], valid[:-1, :] & valid[1:, :], horizontal[1:-1, None]),
    ):
        internal = usable & ((a > 0) ^ (b > 0))
        ids = np.maximum(a[internal], b[internal])
        metres = np.broadcast_to(lengths, a.shape)[internal]
        edges += np.bincount(ids, weights=metres, minlength=count + 1)
    return Patches(labels, area, edges)


def patch_metrics(patches, landscape_area_m2, keep):
    """The area denominator includes all valid cover, including water."""
    area = patches.area_m2[keep] / 1e4
    landscape_ha = landscape_area_m2 / 1e4
    total = float(area.sum())
    largest = float(area.max(initial=0))
    edge = float(patches.edge_m[keep].sum())
    return {
        "valid_landscape_ha": landscape_ha,
        "n_patches": len(area),
        "n_patches_excluded": len(keep) - 1 - len(area),
        "patch_area_total_ha": total,
        "patch_area_pct_of_valid": 100 * total / landscape_ha if landscape_ha else None,
        "patch_area_mean_ha": float(area.mean()) if len(area) else None,
        "patch_area_median_ha": float(np.median(area)) if len(area) else None,
        "largest_patch_ha": largest,
        "largest_patch_pct_of_valid": 100 * largest / landscape_ha if landscape_ha else None,
        "largest_patch_pct_of_retained_forest": 100 * largest / total if total else None,
        "internal_edge_km": edge / 1000,
        "edge_density_m_per_valid_ha": edge / landscape_ha if landscape_ha else None,
        "effective_mesh_ha": float(np.square(area).sum()) / landscape_ha if landscape_ha else None,
    }
