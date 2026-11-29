"""Bounded Sentinel-2 COG reads and season matching for the Afi River check."""

from itertools import combinations
from urllib.parse import urlsplit

import numpy as np
import rasterio
from rasterio.windows import Window, from_bounds

from .preprocessing import decode_reflectance, nearest_upsample, qa_masks


CRS = "EPSG:32632"
RESOLUTION = 10
BANDS = {"B02": "blue", "B03": "green", "B04": "red", "B08": "nir"}
SCL_REJECT = (0, 1, 3, 8, 9, 10, 11)
SCL_STRICT = (4, 5, 6)
HALO_M = 60
SCL_ASSET = "scl"
PAIR_YEARS = (2020, 2024)
WINDOW_MIN = 0.90
CORE_MIN = 0.95
COMPOSITE_MIN = 0.95
OBS_MIN = 3


def aligned_window(src, bounds, resolution):
    """Refuse partial coverage, grid shifts or large reads before decoding pixels."""
    if (str(src.crs) != CRS or src.count != 1 or src.res != (resolution, resolution)
            or src.transform.a <= 0 or src.transform.e >= 0 or src.transform.b or src.transform.d):
        raise ValueError("Unexpected Sentinel-2 CRS, band count or native grid")
    offsets = tuple(from_bounds(*bounds, src.transform).flatten())
    integers = tuple(round(value) for value in offsets)
    if not np.allclose(offsets, integers, rtol=0, atol=1e-6):
        raise ValueError("Target bounds are not aligned to the Sentinel-2 grid")
    col, row, width, height = integers
    if (not 0 < width * height <= 112_000 or not (0 <= col < col + width <= src.width)
            or not (0 <= row < row + height <= src.height)):
        raise ValueError("Target window is too large or not fully covered by the tile")
    return Window(col, row, width, height)


def read_cog_window(asset, bounds, resolution):
    """Read native pixels from an Earth Search public COG; never fetch the full object."""
    url = urlsplit(asset["href"])
    if ((url.scheme, url.hostname) != ("https", "e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com")
            or not url.path.startswith("/sentinel-2-c1-l2a/") or url.query or url.fragment):
        raise ValueError("Expected a public Sentinel-2 Collection 1 COG URL")
    # Some intermediaries stall on parallel TIFF block reads. The two S3 URL
    # forms below name the same public object and keep the read window fixed.
    alternate = f"https://s3.us-west-2.amazonaws.com/e84-earth-search-sentinel-data{url.path}"
    for transport in (url.geturl(), alternate):
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_TIMEOUT="35",
                              GDAL_HTTP_MAX_RETRY="1", GDAL_HTTP_RETRY_DELAY="1",
                              GDAL_HTTP_MULTIRANGE="SERIAL"), rasterio.open(transport) as src:
                window = aligned_window(src, bounds, resolution)
                pixels = src.read(1, window=window, masked=True).filled(0)
                return pixels, {"scale": src.scales[0], "offset": src.offsets[0], "dtype": src.dtypes[0],
                                "nodata": src.nodata, "transport_url": transport}
        except rasterio.errors.RasterioIOError:
            if transport == alternate:
                raise


def decode_cog_band(pixels, asset, encoding):
    """Apply Collection 1 STAC scale/offset once to native uint16 DNs."""
    metadata = asset["raster:bands"][0]
    scale, offset = float(metadata["scale"]), float(metadata["offset"])
    if (pixels.dtype != np.uint16 or metadata.get("nodata") != 0 or encoding["nodata"] not in (0, None)
            or not 0 < scale <= 1 or not np.isfinite(offset)):
        raise ValueError("Unexpected Sentinel-2 COG band encoding")
    embedded = (encoding["scale"], encoding["offset"])
    if not np.allclose(embedded, (scale, offset), rtol=0, atol=1e-9):
        raise ValueError("COG and STAC reflectance scale/offset disagree")
    return decode_reflectance(pixels, 1 / scale, offset / scale)


def target_masks(scl20, bands=None):
    """Expand native SCL by nearest neighbour, buffer cloud/shadow, then trim the halo."""
    if scl20.ndim != 2 or not np.isin(scl20, np.arange(12)).all():
        raise ValueError("Unexpected Sentinel-2 scene classification raster")
    scl10 = nearest_upsample(scl20)
    halo = HALO_M // RESOLUTION
    trim = (slice(halo, -halo), slice(halo, -halo))
    vectors = bands if bands is not None else {"scl": scl10}
    masks = qa_masks(scl10, vectors, SCL_REJECT, SCL_STRICT, HALO_M, RESOLUTION)
    return scl10[trim], {name: mask[trim] for name, mask in masks.items()}


def matched_dates(rows):
    """Select two screened dates per month/year, minimizing differences in day of month."""
    selected = {year: [] for year in PAIR_YEARS}
    for month in (1, 2):
        eligible = [[r for r in rows if r["date"].startswith(f"{year}-{month:02d}-")
                     and r["eligible"]] for year in PAIR_YEARS]
        if min(map(len, eligible)) < 2:
            return None
        date_pairs = [list(combinations(sorted(year, key=lambda r: r["date"]), 2)) for year in eligible]

        def score(first, second):
            dates = tuple(r["date"] for r in (*first, *second))
            days_apart = [abs(int(a["date"][-2:]) - int(b["date"][-2:])) for a, b in zip(first, second)]
            coverage = sum(r["local_buffered_fraction"] for r in (*first, *second))
            return sum(days_apart), max(days_apart), -coverage, dates

        first, second = min(((a, b) for a in date_pairs[0] for b in date_pairs[1]), key=lambda pair: score(*pair))
        selected[PAIR_YEARS[0]].extend(r["date"] for r in first)
        selected[PAIR_YEARS[1]].extend(r["date"] for r in second)
    return selected
