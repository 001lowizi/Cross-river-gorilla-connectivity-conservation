"""Native window reads and display-only alignment for reference-product checks."""

from dataclasses import dataclass
from math import ceil, floor

import numpy as np
from pyproj import Transformer
from rasterio.crs import CRS
from rasterio.features import geometry_mask
from rasterio.transform import Affine
from rasterio.warp import Resampling, reproject, transform_bounds
from rasterio.windows import Window, from_bounds
from shapely.geometry import mapping
from shapely.ops import transform


DISPLAY_NODATA = -1


@dataclass
class NativeCrop:
    values: np.ndarray
    inside: np.ndarray
    grid: Affine
    crs: CRS


def read_native_crop(src, bounds, domain, pilot_crs) -> NativeCrop | None:
    """Read a small source window; count native cell centres in the pilot domain."""
    if src.driver != "GTiff" or src.count < 1 or not src.crs:
        raise ValueError("Reference source lacks its expected raster or grid")
    left, bottom, right, top = transform_bounds(pilot_crs, src.crs, *bounds, densify_pts=21)
    left, bottom = max(left, src.bounds.left), max(bottom, src.bounds.bottom)
    right, top = min(right, src.bounds.right), min(top, src.bounds.top)
    if left >= right or bottom >= top:
        return None
    w = from_bounds(left, bottom, right, top, src.transform)
    x0, y0 = max(0, floor(w.col_off)), max(0, floor(w.row_off))
    x1, y1 = min(src.width, ceil(w.col_off + w.width)), min(src.height, ceil(w.row_off + w.height))
    window = Window(x0, y0, x1 - x0, y1 - y0)
    if not 0 < window.width * window.height <= 1_500_000:
        raise ValueError("Reference crop would exceed the bounded read size")
    grid = src.window_transform(window)
    values = src.read(1, window=window)
    project = Transformer.from_crs(pilot_crs, src.crs, always_xy=True).transform
    native_domain = transform(project, domain.segmentize(100))
    inside = geometry_mask([mapping(native_domain)], values.shape, grid, invert=True)
    return NativeCrop(values, inside, grid, src.crs)


def display_crop(crop: NativeCrop, valid: np.ndarray, grid: Affine, crs: str, inside: np.ndarray) -> np.ndarray:
    """Nearest-neighbour display values; no pixels outside the pilot envelope."""
    if valid.shape != crop.values.shape:
        raise ValueError("Reference validity mask is on a different source grid")
    dst = np.full(inside.shape, DISPLAY_NODATA, dtype=np.int16)
    reproject(
        np.where(valid, crop.values, DISPLAY_NODATA).astype(np.int16), dst,
        src_transform=crop.grid, src_crs=crop.crs, src_nodata=DISPLAY_NODATA,
        dst_transform=grid, dst_crs=crs, dst_nodata=DISPLAY_NODATA, resampling=Resampling.nearest,
    )
    dst[~inside] = DISPLAY_NODATA
    return dst


def class_counts(values: np.ndarray) -> dict[int, int]:
    labels, counts = np.unique(values, return_counts=True)
    return {int(label): int(count) for label, count in zip(labels, counts)}
