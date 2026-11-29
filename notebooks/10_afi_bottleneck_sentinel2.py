"""Screen a small Sentinel-2 window at the Afi River bottleneck before compositing."""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
import rasterio
import requests
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.warp import transform_bounds
from rasterio.windows import Window
from requests.adapters import HTTPAdapter
from shapely.geometry import box
from urllib3.util.retry import Retry

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from cross_river_gorilla.preprocessing import masked_median
from cross_river_gorilla.reference import display_crop, read_native_crop
from cross_river_gorilla.sentinel2_target import (
    BANDS, COMPOSITE_MIN, CORE_MIN, CRS, HALO_M, OBS_MIN, PAIR_YEARS, RESOLUTION,
    SCL_ASSET, SCL_REJECT, SCL_STRICT, WINDOW_MIN, decode_cog_band, matched_dates, read_cog_window, target_masks,
)
from cross_river_gorilla.tmf_analysis import VERSION, sha256


SEARCH = "https://earth-search.aws.element84.com/v1/search"
COLLECTION = "sentinel-2-c1-l2a"
TILE = "T32NMM"
SIZE_M = 3200
CORE_SIZE_M = 600
POINTS_CSV = PROJECT / "outputs/tmf_bottlenecks/bottleneck_locations.csv"
CATALOGUE = PROJECT / "data/interim/s2_l2a_catalogue_2020_2024.csv"
CACHE = PROJECT / "data/interim/afi_bottleneck_sentinel2/c1"
OUTPUT = PROJECT / "outputs/afi_bottleneck_sentinel2"


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_json(path, record):
    path.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def target_window():
    locations = pd.read_csv(POINTS_CSV).query(
        'year == 2024 and area_a == "Afi Mountain" and area_b == "Mbe Mountains"'
        ' and section_type == "between wider components"'
    )
    if set(locations.forest_definition) != {"strict", "broad"} or len(locations) != 2:
        raise ValueError("Expected the two archived 2024 candidate centres")
    project = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)
    points = {r.forest_definition: {"lon": r.longitude, "lat": r.latitude,
                                    "utm": project.transform(r.longitude, r.latitude),
                                    "tmf_row": int(r.row), "tmf_column": int(r.column),
                                    "tmf_width_cells": int(r.limiting_width_cells)} for r in locations.itertuples()}
    x, y = (round(value / 20) * 20 for value in points["strict"]["utm"])
    half = SIZE_M // 2
    bounds = (x - half, y - half, x + half, y + half)
    return points, bounds


def read_catalogue(bounds, cache):
    retained = None
    cdse_sha = None
    if CATALOGUE.is_file():
        table = pd.read_csv(CATALOGUE)
        retained = table.loc[(table.tile == TILE) & table.date.str.match(r"(2020|2024)-(01|02)-")]
        cdse_sha = sha256(CATALOGUE)
    pinned = cache / "stac_items.json"
    if pinned.is_file():
        record = json.loads(pinned.read_bytes())
        if (tuple(record["bounds_utm"]) != bounds or (cdse_sha and record["cdse_sha256"] not in (None, cdse_sha))
                or record["collection"] != COLLECTION):
            raise ValueError("The retained STAC entries describe different catalogue inputs or bounds")
        return record, retained

    bbox = transform_bounds(CRS, "EPSG:4326", *bounds)
    items, searches = {}, {}
    with requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=Retry(
            total=2, backoff_factor=1, status_forcelist=(429, 502, 503, 504), allowed_methods={"GET"},
        )))
        for year in PAIR_YEARS:
            params = {"collections": COLLECTION, "bbox": ",".join(map(str, bbox)), "limit": 100,
                      "datetime": f"{year}-01-01T00:00:00Z/{year}-02-29T23:59:59Z"}
            response = session.get(SEARCH, params=params, timeout=(12, 32))
            response.raise_for_status()
            searches[year] = response.url
            page = response.json()
            features = list(page["features"])
            for _ in range(3):
                next_page = next((link["href"] for link in page.get("links", []) if link["rel"] == "next"), None)
                if not next_page:
                    break
                if urlsplit(next_page).netloc != urlsplit(SEARCH).netloc:
                    raise ValueError("Unexpected Earth Search pagination URL")
                response = session.get(next_page, timeout=(12, 32))
                response.raise_for_status()
                page = response.json()
                features.extend(page["features"])
            if any(link["rel"] == "next" for link in page.get("links", [])):
                raise ValueError("Target STAC search exceeded the bounded pagination limit")
            for item in features:
                if f"_{TILE}_" not in item["id"] or item.get("collection") != COLLECTION:
                    continue
                props = item["properties"]
                date = props["datetime"][:10]
                choices = set(retained.loc[retained.date == date, "name"]) if retained is not None else set()
                previous = items.get(date)

                def rank(value):
                    candidate = value["properties"]
                    return (candidate.get("s2:product_uri") in choices,
                            tuple(int(v) for v in candidate["s2:processing_baseline"].split(".")), value["id"])

                if previous is None or rank(item) > rank(previous):
                    items[date] = item
    record = {"bounds_utm": bounds, "collection": COLLECTION, "searches": searches, "catalogue_retrieved_utc": utc_now(),
              "cdse_sha256": cdse_sha, "items": dict(sorted(items.items()))}
    write_json(pinned, record)
    return record, retained


def scl_cache(item, cache, bounds, offline=False):
    path = cache / f"{item['id']}_SCL.npy"
    if path.is_file():
        values = np.load(path, allow_pickle=False)
    else:
        if offline:
            raise FileNotFoundError(path)
        values, encoding = read_cog_window(item["assets"][SCL_ASSET], bounds, 20)
        if encoding["dtype"] != "uint8" or encoding["nodata"] not in (0, None):
            raise ValueError("Unexpected SCL band encoding")
        with path.with_suffix(".part").open("wb") as handle:
            np.save(handle, values, allow_pickle=False)
        path.with_suffix(".part").replace(path)
    if values.shape != ((SIZE_M + 2 * HALO_M) // 20,) * 2 or values.dtype != np.uint8:
        raise ValueError("Cached SCL window does not match the expected native shape")
    return values


def centre_slice():
    offset = (SIZE_M - CORE_SIZE_M) // (2 * RESOLUTION)
    return (slice(offset, offset + CORE_SIZE_M // RESOLUTION),) * 2


def screen_date(date, item, retained, cache, padded, offline):
    props = item["properties"]
    choices = set(retained.loc[retained.date == date, "name"]) if retained is not None else None
    product = props.get("s2:product_uri")
    row = {"date": date, "stac_datetime_utc": props["datetime"], "tile": TILE, "earth_search_item": item["id"],
           "sentinel_product": product, "processing_baseline": props.get("s2:processing_baseline"),
           "scene_cloud_pct": props.get("eo:cloud_cover"), "in_retained_cdse_catalogue": None if choices is None else bool(choices),
           "exact_retained_cdse_product": None if choices is None else product in choices, "scl_url": item["assets"][SCL_ASSET]["href"],
           "status": "screened", "eligible": False}
    try:
        values = scl_cache(item, cache, padded, offline)
        scl, masks = target_masks(values)
    except (OSError, ValueError, rasterio.errors.RasterioError) as exc:
        return {**row, "status": type(exc).__name__}
    core = centre_slice()
    row.update(local_cloud_fraction=float(np.isin(scl, (8, 9, 10)).mean()),
               local_shadow_fraction=float((scl == 3).mean()), core_cloud_fraction=float(np.isin(scl[core], (8, 9, 10)).mean()),
               core_shadow_fraction=float((scl[core] == 3).mean()), local_nodata_fraction=float((scl == 0).mean()),
               local_dark_or_unclassified_fraction=float(np.isin(scl, (2, 7)).mean()),
               local_primary_fraction=float(masks["primary"].mean()), local_strict_fraction=float(masks["strict"].mean()),
               local_buffered_fraction=float(masks["buffered"].mean()), core_buffered_fraction=float(masks["buffered"][core].mean()))
    row["eligible"] = row["local_buffered_fraction"] >= WINDOW_MIN and row["core_buffered_fraction"] >= CORE_MIN
    return row


def probe(args):
    points, bounds = target_window()
    args.cache.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    if args.offline and not (args.cache / "stac_items.json").is_file():
        raise ValueError("An offline run needs the previously acquired target STAC catalogue")
    catalogue, retained = read_catalogue(bounds, args.cache)
    padded = (bounds[0] - HALO_M, bounds[1] - HALO_M, bounds[2] + HALO_M, bounds[3] + HALO_M)

    def inspect(entry):
        date, item = entry
        return screen_date(date, item, retained, args.cache, padded, args.offline)

    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(inspect, catalogue["items"].items()))
    dates = matched_dates(rows)
    candidates = pd.DataFrame(rows)
    candidates["selected_for_reflectance"] = candidates.date.isin(sum(dates.values(), []) if dates else [])
    candidates.to_csv(args.output / "availability.csv", index=False, float_format="%.8f")
    report = {"screened_utc": utc_now(), "crs": CRS, "bounds_utm": bounds, "processing_bounds_utm": padded,
              "window_m": SIZE_M, "core_m": CORE_SIZE_M, "markers": points, "tile": TILE,
              "input_bottlenecks_sha256": sha256(POINTS_CSV), "retained_cdse_sha256": catalogue["cdse_sha256"],
              "stac_collection": COLLECTION, "stac_searches": catalogue["searches"],
              "stac_retrieved_utc": catalogue["catalogue_retrieved_utc"],
              "scl_native_m": 20, "cloud_shadow_buffer_m": HALO_M, "scl_rejected": SCL_REJECT,
              "scl_strict_keep": SCL_STRICT, "eligible_window_fraction": WINDOW_MIN, "eligible_core_fraction": CORE_MIN,
              "selected_dates": dates, "reflectance_availability": "not assessed in SCL screen",
              "decision": "Enough screened dates to read bounded reflectance" if dates else "Insufficient matched screened dates"}
    write_json(args.output / "availability_summary.json", report)
    print(report["decision"], dates, flush=True)
    return report


def read_reflectance(date, item, cache, padded, offline):
    path = cache / f"{item['id']}_reflectance.npz"
    assets = item["assets"]
    if path.is_file():
        with np.load(path, allow_pickle=False) as saved:
            numbers = {band: saved[band] for band in BANDS}
            encodings = json.loads(saved["encodings"].item())
    else:
        numbers, encodings = {}, {}
        for band, key in BANDS.items():
            band_path = cache / f"{item['id']}_{band}.npz"
            if band_path.is_file():
                with np.load(band_path, allow_pickle=False) as saved:
                    numbers[band] = saved["pixels"]
                    encodings[band] = json.loads(saved["encoding"].item())
            else:
                if offline:
                    raise FileNotFoundError(band_path)
                try:
                    numbers[band], encodings[band] = read_cog_window(assets[key], padded, RESOLUTION)
                except rasterio.errors.RasterioIOError as exc:
                    raise OSError(f"{band} window read failed: {exc.__cause__ or exc}") from exc
                with band_path.with_suffix(".part").open("wb") as handle:
                    np.savez_compressed(handle, pixels=numbers[band], encoding=json.dumps(encodings[band]))
                band_path.with_suffix(".part").replace(band_path)
        with path.with_suffix(".part").open("wb") as handle:
            np.savez_compressed(handle, **numbers, encodings=json.dumps(encodings))
        path.with_suffix(".part").replace(path)

    decoded = {band: decode_cog_band(numbers[band], assets[key], encodings[band]) for band, key in BANDS.items()}
    scl = scl_cache(item, cache, padded, offline=True)
    _, masks = target_masks(scl, decoded)
    halo_px = HALO_M // RESOLUTION
    trim = (slice(halo_px, -halo_px),) * 2
    bands = {band: array[trim] for band, array in decoded.items()}
    props = item["properties"]
    details = {"date": date, "item": item["id"], "stac_datetime_utc": props["datetime"],
               "product": props["s2:product_uri"], "platform": props.get("platform"),
               "processing_baseline": props["s2:processing_baseline"], "buffered_fraction": float(masks["buffered"].mean()),
               "core_buffered_fraction": float(masks["buffered"][centre_slice()].mean()),
               "scl_window_sha256": sha256(cache / f"{item['id']}_SCL.npy"), "reflectance_window_sha256": sha256(path),
               "reflectance_assets": {band: {"url": assets[key]["href"], "stac_band": assets[key]["raster:bands"][0],
                                             "geotiff_encoding": encodings[band]} for band, key in BANDS.items()}}
    return {"bands": bands, "masks": masks}, details


def support_stats(mask):
    return {"window": float(mask.mean()), "central_600m": float(mask[centre_slice()].mean())}


def read_tmf_context(folder, points, bounds, support_shape):
    """Check the referenced native cells; use nearest-neighbour alignment for display only."""
    metadata = json.loads((folder / "run_manifest.json").read_bytes())
    transform = from_origin(bounds[0], bounds[3], RESOLUTION, RESOLUTION)
    project = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)
    layers, footprints, receipts = {}, {}, {}
    for year in PAIR_YEARS:
        path = folder / f"forest_condition_{year}.tif"
        with rasterio.open(path) as src:
            if (not src.crs or src.crs.to_epsg() != 4326 or src.tags().get("product") != VERSION
                    or list(src.transform)[:6] != metadata["native_window"]["transform"]
                    or list(src.shape) != metadata["native_window"]["shape"]):
                raise ValueError("The local TMF raster does not match the published run")
            crop = read_native_crop(src, bounds, box(*bounds), CRS)
            if crop is None:
                raise ValueError("No TMF coverage of the window")
            layers[year] = display_crop(crop, (crop.values >= 1) & (crop.values <= 6),
                                        transform, CRS, np.ones(support_shape, dtype=bool))
            classes = {}
            for name, point in points.items():
                width = point["tmf_width_cells"]
                c, r = point["tmf_column"] - width // 2, point["tmf_row"] - width // 2
                native = src.read(1, window=Window(c, r, width, width), masked=True)
                counts = np.bincount(native.compressed(), minlength=7)
                classes[name] = {"square_counts_by_code": counts[1:7].tolist(),
                                 "centre_code": int(native[width // 2, width // 2]),
                                 "native_codes": native.filled(255).tolist()}
                footprints[name] = [project.transform(*(src.transform * rc))
                                    for rc in ((c, r), (c + width, r), (c + width, r + width), (c, r + width))]
            receipts[year] = {"path": path.name, "sha256": sha256(path), "native_square_classes": classes}
    return layers, footprints, receipts


def load_locator(bounds):
    """Boundary-derived locator geometries for the figure inset.

    Uses only the adopted local boundary files; returns ``(None, [])`` when any
    of them is absent so the figure degrades to a locator-free layout.
    """
    boundary = PROJECT / "data/external/boundaries"
    envelope_file = boundary / "analytical_envelope_concave_20261125.geojson"
    sites_file = boundary / "wdpca_working_boundaries_20261128.geojson"
    nigeria_file = boundary / "nigeria_adm0_gbopen_20261125.geojson"
    files = (envelope_file, sites_file, nigeria_file)
    if not all(path.is_file() for path in files):
        return None, []
    from shapely import union_all
    from shapely.geometry import shape

    from cross_river_gorilla.tmf_analysis import LANDSCAPE, read_regions
    regions = read_regions(envelope_file, sites_file)
    nigeria = union_all([shape(feature["geometry"])
                         for feature in json.loads(nigeria_file.read_bytes())["features"]])
    window = transform_bounds(CRS, "EPSG:4326", *bounds, densify_pts=21)
    return {"nigeria": nigeria, "envelope": regions[LANDSCAPE], "sites": regions, "window": window}, \
        [path.name for path in files]


def composite(args):
    """Only retrieve the four selected spectral bands after the local SCL gate passes."""
    probe_path = args.output / "availability_summary.json"
    preliminary = json.loads(probe_path.read_bytes())
    if not preliminary["selected_dates"]:
        print("No matched set passed the local SCL screen; no composites produced.")
        return
    points, bounds = target_window()
    if (tuple(preliminary["bounds_utm"]) != bounds or preliminary["input_bottlenecks_sha256"] != sha256(POINTS_CSV)
            or preliminary["stac_collection"] != COLLECTION or not (args.cache / "stac_items.json").is_file()):
        raise ValueError("Run the SCL probe for these inputs before reading reflectance")
    catalogue, _ = read_catalogue(bounds, args.cache)
    dates = {year: preliminary["selected_dates"][str(year)] for year in PAIR_YEARS}
    padded = preliminary["processing_bounds_utm"]
    ledger = {"run_utc": utc_now(), "availability_sha256": sha256(probe_path), "collection": COLLECTION,
              "selected_dates": dates, "band_resolution_m": RESOLUTION, "qa_native_resolution_m": 20, "crs": CRS,
              "bounds_utm": bounds, "processing_bounds_utm": padded, "scl_mask": "buffered (60 m)",
              "observations_per_pixel_required": OBS_MIN, "common_support_fraction_required": COMPOSITE_MIN,
              "data": [], "read_failures": []}

    def fetch_date(date):
        try:
            return date, *read_reflectance(date, catalogue["items"][date], args.cache, padded, args.offline)
        except (OSError, ValueError, rasterio.errors.RasterioError) as exc:
            return date, None, {"date": date, "error_type": type(exc).__name__, "reason": str(exc)}

    records = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for date, record, info in pool.map(fetch_date, sum(dates.values(), [])):
            if record is None:
                ledger["read_failures"].append(info)
            else:
                records[date] = record
                ledger["data"].append(info)
            print(f"{date}: {'reflectance window ready' if record is not None else 'reflectance read failed'}", flush=True)
    manifest = args.output / "run_manifest.json"
    if ledger["read_failures"]:
        ledger["decision"] = "Selected reflectance reads incomplete; no matched composite produced"
        write_json(manifest, ledger)
        print(ledger["decision"], [entry["date"] for entry in ledger["read_failures"]])
        return

    composites = {year: masked_median([records[date] for date in dates[year]], "buffered") for year in PAIR_YEARS}
    common = np.logical_and.reduce([product["n_obs"] >= OBS_MIN for product in composites.values()])
    strict_counts = {year: np.count_nonzero([records[d]["masks"]["buffered"] & records[d]["masks"]["strict"]
                                             for d in dates[year]], axis=0) for year in PAIR_YEARS}
    strict_common = np.logical_and.reduce([count >= OBS_MIN for count in strict_counts.values()])
    ledger["support_by_year"] = {year: {**support_stats(product["n_obs"] >= OBS_MIN),
                                       "observation_counts": np.bincount(product["n_obs"].ravel(), minlength=5).tolist()}
                                 for year, product in composites.items()}
    ledger["shared_support"] = support_stats(common)
    ledger["shared_strict_buffered_sensitivity"] = support_stats(strict_common)
    adequate = min(ledger["shared_support"].values()) >= COMPOSITE_MIN
    ledger["decision"] = "Adequate for a targeted visual cross-check" if adequate else "Insufficient common reflectance support"
    if adequate:
        from cross_river_gorilla.sentinel2_target_maps import save_maps

        tmf, footprints, ledger["tmf_display_sources"] = read_tmf_context(args.tmf, points, bounds, common.shape)
        native = ledger["tmf_display_sources"]
        ledger["native_classes_identical_at_fixed_markers"] = {
            name: native[2020]["native_square_classes"][name]["native_codes"] ==
                  native[2024]["native_square_classes"][name]["native_codes"] for name in points
        }
        locator, locator_files = load_locator(bounds)
        ledger["locator_inset"] = {"files": locator_files, "drawn": bool(locator)}
        save_maps(args.output, composites, common, bounds, points, dates, tmf, footprints, locator=locator)
        arrays = {f"{year}_{band}": values for year, result in composites.items() for band, values in result["bands"].items()}
        arrays.update({f"{year}_n_obs": result["n_obs"] for year, result in composites.items()})
        np.savez_compressed(args.cache / "endpoint_composites.npz", **arrays, common=common)
        ledger["panels"] = ["sentinel2_composite_panels.png", "jrc_tmf_overlay.png"]
    write_json(manifest, ledger)
    print(ledger["decision"], ledger["shared_support"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=("probe", "composite"), default="probe")
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--tmf", type=Path, default=PROJECT / "outputs/tmf_v1_2025")
    parser.add_argument("--offline", action="store_true", help="Use only already cached inputs")
    args = parser.parse_args()
    if args.mode == "probe":
        probe(args)
    else:
        composite(args)
