"""Read versioned JRC TMF inputs and measure their native geographic grid."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from math import ceil, floor

import numpy as np
import rasterio
from pyproj import Geod
from rasterio.features import geometry_mask
from rasterio.transform import Affine, array_bounds
from rasterio.windows import Window, from_bounds
from shapely import intersects_xy, union_all
from shapely.geometry import shape


VERSION = "JRC Tropical Moist Forest v1.2025, Annual Change Collection"
SOURCE = "https://forobs.jrc.ec.europa.eu/TMF/data"
MIRROR = "https://data.source.coop/epoch/jrc-tmf/v1_2025/N10_E0"
WDPCA = (
    "https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/"
    "The_World_Database_of_Protected_Areas/MapServer/1/query"
)
YEARS = (2020, 2021, 2022, 2023, 2024)
CLASSES = {
    0: "Undefined / source-masked (excluded)",
    1: "Undisturbed tropical moist forest",
    2: "Degraded tropical moist forest",
    3: "Deforested land",
    4: "Tropical moist forest regrowth",
    5: "Permanent and seasonal water",
    6: "Other land cover",
}
FOREST = {"strict": (1,), "broad": (1, 2), "with_regrowth": (1, 2, 4)}
SITE_IDS = {"Afi Mountain": 354003, "Afi River": 36919, "Mbe Mountains": 354002, "Okwangwo": 20299}
LANDSCAPE = "Full envelope"
MATRIX = "Intervening matrix"
GEOD = Geod(ellps="WGS84")


@dataclass(frozen=True)
class Grid:
    """A north-up WGS 84 (EPSG:4326) pixel grid."""

    shape: tuple[int, int]
    transform: Affine

    @property
    def bounds(self):
        return array_bounds(*self.shape, self.transform)

    def centres(self):
        rows, cols = self.shape
        dx, _, west, _, dy, north = self.transform[:6]
        return west + (np.arange(cols) + 0.5) * dx, north + (np.arange(rows) + 0.5) * dy

    def mask(self, polygon):
        return geometry_mask([polygon], self.shape, self.transform, invert=True, all_touched=False)

    def cell_areas(self):
        """Whole-cell ellipsoidal m²; area is constant across each row."""
        dx, _, west, _, dy, north = self.transform[:6]
        longitudes = [west, west + dx, west + dx, west]
        edges = north + np.arange(self.shape[0] + 1) * dy
        by_row = np.array([
            abs(GEOD.polygon_area_perimeter(longitudes, [top, top, bottom, bottom])[0])
            for top, bottom in zip(edges[:-1], edges[1:])
        ])
        return np.broadcast_to(by_row[:, None], self.shape)

    def face_lengths(self):
        """Horizontal geodesic lengths at row boundaries and vertical side lengths, in m."""
        dx, _, west, _, dy, north = self.transform[:6]
        edges = north + np.arange(self.shape[0] + 1) * dy
        left = np.full_like(edges, west)
        _, _, width = GEOD.inv(left, edges, left + dx, edges)
        _, _, height = GEOD.inv(left[:-1], edges[:-1], left[1:], edges[1:])
        return width, height


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_regions(envelope_path, sites_path):
    envelope = union_all([
        shape(feature["geometry"]) for feature in json.loads(envelope_path.read_bytes())["features"]
    ])
    features = json.loads(sites_path.read_bytes())["features"]
    raw = {int(f["properties"]["site_id"]): shape(f["geometry"]) for f in features}
    if len(features) != 4 or set(raw) != set(SITE_IDS.values()):
        raise ValueError("Expected all four WDPCA working sites, exactly once")

    park = raw[SITE_IDS["Okwangwo"]]
    if park.geom_type != "MultiPolygon" or len(park.geoms) != 2:
        raise ValueError("Cross River National Park no longer matches the audited two-part geometry")
    raw[SITE_IDS["Okwangwo"]] = max(park.geoms, key=lambda part: part.centroid.y)
    if any(g.is_empty or not g.is_valid for g in (envelope, *raw.values())):
        raise ValueError("The adopted envelope and working sites must be nonempty and valid")

    regions = {name: raw[site_id].intersection(envelope) for name, site_id in SITE_IDS.items()}
    if any(g.is_empty or g.area == 0 for g in regions.values()):
        raise ValueError("A working site does not intersect the adopted envelope")
    return {LANDSCAPE: envelope, **regions, MATRIX: envelope.difference(union_all(list(regions.values())))}


def read_annual_tile(path, envelope):
    with rasterio.open(path) as src:
        if (src.driver != "GTiff" or not src.crs or src.crs.to_epsg() != 4326
                or src.count != 1 or src.dtypes[0] != "uint8"):
            raise ValueError(f"Unexpected TMF band or CRS: {path}")
        if src.transform.b or src.transform.d or src.transform.a <= 0 or src.transform.e >= 0:
            raise ValueError(f"Expected north-up TMF grid: {path}")
        w = from_bounds(*envelope.bounds, transform=src.transform)
        left, top = floor(w.col_off), floor(w.row_off)
        right, bottom = ceil(w.col_off + w.width), ceil(w.row_off + w.height)
        if not (0 <= left < right <= src.width and 0 <= top < bottom <= src.height
                and (right - left) * (bottom - top) <= 4_000_000):
            raise ValueError(f"Expected a bounded window fully inside tile N10_E0: {path}")
        window = Window(left, top, right - left, bottom - top)
        values = src.read(1, window=window)
        source_masked = src.read_masks(1, window=window) == 0
        values[source_masked] = 0
        if values.shape != (bottom - top, right - left) or np.any(values > 6):
            raise ValueError(f"Incomplete read or unexpected TMF codes: {path}")
        grid = Grid(values.shape, src.window_transform(window))
        metadata = {
            "crs": str(src.crs), "native_resolution_degrees": list(src.res),
            "tile_shape": [src.height, src.width], "tile_transform": list(src.transform)[:6],
            "tile_bounds": list(src.bounds), "dtype": src.dtypes[0], "declared_nodata": src.nodata,
            "mask_flags": [flag.name for flag in src.mask_flag_enums[0]],
            "masked_source_cells_inside_envelope": int(np.count_nonzero(source_masked & grid.mask(envelope))),
            "window_col_row_width_height": [left, top, right - left, bottom - top],
        }
    return values, grid, metadata


def read_mirror_receipt(cache, year):
    receipt = cache / f"AnnualChange_{year}.json"
    if receipt.is_file():
        record = json.loads(receipt.read_bytes())
    else:
        record = json.loads((cache / "download_manifest.json").read_bytes())[str(year)]
    if record["url"] != f"{MIRROR}/AnnualChange_{year}.tif":
        raise ValueError(f"Not the expected TMF v1.2025 mirror asset for {year}")
    return record


def load_annual_tiles(cache, envelope, intermediate_mirror=None):
    """Prefer the direct JRC files; a scanned same-release mirror may fill interim years."""
    layers, sources = {}, {}
    for year in YEARS:
        path = cache / f"JRC_TMF_AnnualChange_v1_{year}_AFR_ID53_N10_E0.tif"
        receipt = path.with_suffix(".json")
        if intermediate_mirror is not None and year not in (2020, 2024) and not receipt.is_file():
            path = intermediate_mirror / f"AnnualChange_{year}.tif"
            record = read_mirror_receipt(intermediate_mirror, year)
            transport = "Epoch COG mirror of JRC TMF v1.2025"
        else:
            record = json.loads(receipt.read_bytes())
            transport = "European Commission JRC direct download"
        if path.stat().st_size != record["bytes"] or sha256(path) != record["sha256"]:
            raise ValueError(f"TMF input differs from the recorded download: {path}")
        values, grid, metadata = read_annual_tile(path, envelope)
        if year == YEARS[0]:
            baseline, baseline_metadata = grid, metadata
        elif grid != baseline or any(metadata[key] != baseline_metadata[key] for key in (
            "tile_shape", "tile_transform", "window_col_row_width_height",
        )):
            raise ValueError(f"TMF input grid is misaligned for {year}")
        layers[year] = values
        sources[year] = {**record, "transport": transport, **metadata}
    return layers, baseline, sources


def histogram(values, areas, domain, size):
    codes = values[domain]
    return (np.bincount(codes, minlength=size),
            np.bincount(codes, weights=areas[domain], minlength=size))


def verify_preliminary(layers, grid, envelope, independent_assets=None):
    """Check the old unweighted percentages via explicit point-in-polygon and counts."""
    longitude, latitude = grid.centres()
    independent = intersects_xy(envelope, longitude[None, :], latitude[:, None])
    mask_difference = int(np.count_nonzero(independent != grid.mask(envelope)))
    if mask_difference:
        raise ValueError(f"Independent and rasterized centre masks differ at {mask_difference} cells")
    areas = grid.cell_areas()
    start, end = layers[2020], layers[2024]
    valid = independent & (start != 0) & (end != 0)
    inside_count = int(independent.sum())
    valid_count = int(valid.sum())
    expected = {2020: (86.60, 7.75), 2024: (83.78, 9.92)}
    matches = inside_count == 1_466_112
    tables = {}
    for year in (2020, 2024):
        values = layers[year]
        counts = {code: int(np.count_nonzero(values[independent] == code)) for code in CLASSES}
        paired_counts, paired_area = histogram(values, areas, valid, len(CLASSES))
        former_pct = {code: 100 * count / inside_count for code, count in counts.items()}
        matches &= tuple(round(former_pct[code], 2) for code in (1, 2)) == expected[year]
        if independent_assets is not None:
            other_values, other_grid, _ = read_annual_tile(independent_assets / f"AnnualChange_{year}.tif", envelope)
            if other_grid != grid or not np.array_equal(other_values[independent], values[independent]):
                raise ValueError(f"Official JRC tile and mirror differ inside the analysis envelope in {year}")
        tables[year] = {
            "class_cells_all_centres": counts,
            "class_pct_all_centres_unweighted": former_pct,
            "class_pct_paired_valid_unweighted": (100 * paired_counts / valid_count).tolist(),
            "class_pct_paired_valid_area_weighted": (100 * paired_area / paired_area.sum()).tolist(),
            "expected_undisturbed_degraded_pct_rounded": expected[year],
        }
    return {
        "matches_preliminary": matches,
        "independent_method": "Shapely intersects_xy on explicit native cell centres; per-value counts",
        "centre_mask_difference_cells": mask_difference,
        "checked_against_epoch_mirror": independent_assets is not None,
        "all_cell_centres": inside_count,
        "common_valid_endpoint_cells": valid_count,
        "valid_in_2020_only": int(np.count_nonzero(independent & (start != 0) & (end == 0))),
        "valid_in_2024_only": int(np.count_nonzero(independent & (start == 0) & (end != 0))),
        "valid_endpoint_area_ha": float(areas[valid].sum() / 1e4),
        "by_year": tables,
    }


def block_sums(mask, factor):
    """Sum blocks anchored at the crop's upper-left corner, padding with False."""
    rows, cols = mask.shape
    padded = np.pad(mask, ((0, -rows % factor), (0, -cols % factor)))
    blocks = padded.reshape(padded.shape[0] // factor, factor, padded.shape[1] // factor, factor)
    return blocks.sum(axis=(1, 3))
