"""Sentinel-2 reflectance and QA helpers reconstructed for the Stage-3 pilot."""

from __future__ import annotations

import math
import re
import warnings
import xml.etree.ElementTree as ET

import numpy as np
from scipy.ndimage import binary_dilation


# The Sentinel-2 metadata counts B8A between B08 and B09.
BAND_IDS = dict(zip(("B01", "B02", "B03", "B04", "B05", "B06", "B07", "B08",
                     "B8A", "B09", "B10", "B11", "B12"), range(13)))
CLOUD_SHADOW_CLASSES = (3, 8, 9, 10)
MASK_MODES = ("primary", "strict", "buffered")


def parse_radiometry(xml: str, bands: list[str], baseline: str) -> dict:
    """Read BOA quantification and band offsets from Sentinel-2 product XML."""
    try:
        root = ET.fromstring(xml)
        quantifications = []
        offsets = {}
        for element in root.iter():
            tag = element.tag.rsplit("}", 1)[-1]
            if tag == "BOA_QUANTIFICATION_VALUE":
                quantifications.append(float(element.text))
            elif tag == "BOA_ADD_OFFSET":
                band_id = int(element.attrib["band_id"])
                offset = float(element.text)
                if band_id in offsets or not math.isfinite(offset):
                    raise ValueError("Invalid or duplicate BOA_ADD_OFFSET")
                offsets[band_id] = offset
    except (ET.ParseError, ValueError, TypeError, KeyError) as exc:
        raise ValueError("Invalid Sentinel-2 radiometry metadata") from exc
    if len(quantifications) != 1 or not math.isfinite(quantifications[0]) or quantifications[0] <= 0:
        raise ValueError("Expected one positive BOA_QUANTIFICATION_VALUE")

    version = re.fullmatch(r"N?(\d{1,2})\.?(\d{2})", str(baseline).strip(), re.IGNORECASE)
    legacy = version is not None and int(version[1]) < 4
    selected = {}
    for band in bands:
        if band not in BAND_IDS:
            raise ValueError(f"Unknown Sentinel-2 band: {band}")
        band_id = BAND_IDS[band]
        if band_id not in offsets and not legacy:
            raise ValueError(f"Missing BOA_ADD_OFFSET for {band} (baseline {baseline})")
        selected[band] = offsets.get(band_id, 0)
    return {"quantification": quantifications[0], "offsets": selected}


def decode_reflectance(dn: np.ndarray, quantification: float, offset: float) -> np.ndarray:
    """Convert nonzero DN to BOA reflectance without clipping negative values."""
    if not math.isfinite(quantification) or quantification <= 0 or not math.isfinite(offset):
        raise ValueError("Invalid BOA quantification or band offset")
    values = np.asarray(dn, dtype=np.float32)
    valid = np.isfinite(values) & (values != 0)
    return np.where(valid, (values + offset) / quantification, np.float32(np.nan))


def nearest_upsample(coarse: np.ndarray) -> np.ndarray:
    """Replicate each aligned 20 m pixel into four 10 m cells."""
    if np.ndim(coarse) != 2:
        raise ValueError("Expected a two-dimensional native raster")
    return np.repeat(np.repeat(coarse, 2, axis=0), 2, axis=1)


def qa_masks(scl: np.ndarray, bands: dict, reject_primary, strict_keep,
             buffer_m: float, resolution: float) -> dict[str, np.ndarray]:
    """Combine aligned SCL and finite-band support, with two sensitivity masks."""
    scl = np.asarray(scl)
    if scl.ndim != 2 or not bands or any(np.shape(band) != scl.shape for band in bands.values()):
        raise ValueError("SCL and all reflectance bands must share one two-dimensional grid")
    if not math.isfinite(resolution) or resolution <= 0 or not math.isfinite(buffer_m) or buffer_m < 0:
        raise ValueError("Invalid QA buffer distance or pixel spacing")

    primary = np.isfinite(scl) & ~np.isin(scl, list(reject_primary))
    for band in bands.values():
        primary &= np.isfinite(band)
    strict = primary & np.isin(scl, list(strict_keep))
    buffered = primary.copy()
    if buffer_m:
        pixels = buffer_m / resolution
        radius = math.ceil(pixels)
        rows, cols = np.ogrid[-radius:radius + 1, -radius:radius + 1]
        disk = rows**2 + cols**2 <= pixels**2
        cloud_or_shadow = np.isin(scl, CLOUD_SHADOW_CLASSES)
        buffered &= ~binary_dilation(cloud_or_shadow, structure=disk)
    return {"primary": primary, "strict": strict, "buffered": buffered}


def select_clear_tiles(tiles: list[dict], bands: list[str], reject_primary, strict_keep,
                       buffer_m: float, resolution: float) -> dict:
    """Choose the first primary-clear tile per pixel, using its whole vector."""
    if not tiles:
        raise ValueError("Expected at least one readable tile")
    shape = np.shape(tiles[0]["scl"])
    output_bands = {band: np.full(shape, np.nan, dtype=np.float32) for band in bands}
    masks = {mode: np.zeros(shape, dtype=bool) for mode in MASK_MODES}
    source = np.zeros(shape, dtype=np.int32)
    scl = np.zeros_like(tiles[0]["scl"])
    for index, tile in enumerate(tiles, start=1):
        if np.shape(tile["scl"]) != shape:
            raise ValueError("Same-date tiles must share one grid")
        vectors = {band: tile["bands"][band] for band in bands}
        tile_masks = qa_masks(tile["scl"], vectors, reject_primary, strict_keep, buffer_m, resolution)
        take = tile_masks["primary"] & ~masks["primary"]
        source[take] = index
        scl[take] = tile["scl"][take]
        for band, values in vectors.items():
            output_bands[band][take] = values[take]
        for mode in MASK_MODES:
            masks[mode][take] = tile_masks[mode][take]
    return {"bands": output_bands, "masks": masks, "source": source, "scl": scl}


def masked_median(records: list[dict], mask_name: str = "primary") -> dict:
    """Compute same-grid median, median absolute deviation and usable date count."""
    if not records:
        raise ValueError("Expected at least one acquisition record")
    accepted = np.stack([np.asarray(record["masks"][mask_name], dtype=bool) for record in records])
    medians, mad = {}, {}
    for band in records[0]["bands"]:
        values = np.stack([record["bands"][band] for record in records])
        if values.shape != accepted.shape or not np.isfinite(values[accepted]).all():
            raise ValueError("Accepted spectral values must be finite and aligned with the QA grid")
        values = np.where(accepted, values, np.nan)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="All-NaN slice encountered", category=RuntimeWarning)
            medians[band] = np.nanmedian(values, axis=0)
            mad[band] = np.nanmedian(np.abs(values - medians[band]), axis=0)
    return {"bands": medians, "mad": mad, "n_obs": np.count_nonzero(accepted, axis=0)}
