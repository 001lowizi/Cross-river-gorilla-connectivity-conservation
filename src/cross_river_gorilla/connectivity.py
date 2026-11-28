"""Measure continuous mapped forest shared between conservation areas."""

from itertools import combinations

import numpy as np


def pairwise_connectivity(patches, keep, site_masks, cell_areas):
    """A pair is connected when both sites intersect the same retained full-envelope patch."""
    retained = keep[patches.labels]
    by_site = {}
    for name, mask in site_masks.items():
        inside = mask & retained
        by_site[name] = np.bincount(
            patches.labels[inside], weights=cell_areas[inside], minlength=len(keep),
        )

    for a, b in combinations(by_site, 2):
        area_a, area_b = by_site[a], by_site[b]
        shared = (area_a > 0) & (area_b > 0)
        share_a, share_b = area_a[shared].sum(), area_b[shared].sum()
        total_a, total_b = area_a.sum(), area_b.sum()
        yield {
            "area_a": a, "area_b": b, "shared_patches": int(shared.sum()),
            "shares_continuous_patch": bool(shared.any()),
            "full_area_of_shared_patches_ha": float(patches.area_m2[shared].sum()) / 1e4,
            "shared_patch_ha_in_a": float(share_a) / 1e4,
            "shared_patch_ha_in_b": float(share_b) / 1e4,
            "shared_patch_pct_of_retained_forest_in_a": float(100 * share_a / total_a) if total_a else None,
            "shared_patch_pct_of_retained_forest_in_b": float(100 * share_b / total_b) if total_b else None,
        }
