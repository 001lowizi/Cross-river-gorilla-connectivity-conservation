"""Read bounded WorldCover and Hansen reference windows for a dated Stage-3 run.

The output compares product support. It does not produce independent labels,
land-cover maps, loss estimates or accuracy measurements.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import sys
from collections import Counter
from contextlib import ExitStack
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import from_origin
from shapely.geometry import box, mapping

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from cross_river_gorilla.reference import DISPLAY_NODATA, class_counts, display_crop, read_native_crop
from cross_river_gorilla.visualization import figure_caption, map_frame, reflectance_rgb, save_qc_figure


WORLD_TILES = ("N06E006", "N06E009")
WORLD_RELEASES = {2020: "v100", 2021: "v200"}
WORLD_CLASSES = {
    10: ("Tree cover", "#006400"), 20: ("Shrubland", "#ffbb22"), 30: ("Grassland", "#ffff4c"),
    40: ("Cropland", "#f096ff"), 50: ("Built-up", "#fa0000"), 60: ("Bare/sparse", "#b4b4b4"),
    70: ("Snow/ice", "#f0f0f0"), 80: ("Permanent water", "#0064c8"), 90: ("Herbaceous wetland", "#0096a0"),
    95: ("Mangroves", "#00cf75"), 100: ("Moss/lichen", "#fae6a0"),
}
HANSEN = "https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12"
HANSEN_LAYERS = ("datamask", "treecover2000", "lossyear")
AOIS = ("afi_complex", "okwangwo", "matrix_east")
ENV = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "GDAL_HTTP_TIMEOUT": "30",
       "GDAL_HTTP_MAX_RETRY": "1", "GDAL_HTTP_RETRY_DELAY": "1", "GDAL_CACHEMAX": 64 * 1024 * 1024}
ARCHIVED_PREVIEW_DATE = "20261125"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def world_url(year, version, tile):
    return f"https://esa-worldcover.s3.amazonaws.com/{version}/{year}/map/ESA_WorldCover_10m_{year}_{version}_{tile}_Map.tif"


def check_worldcover(datasets, bounds, domain, crs, grid, inside):
    native_counts, used = Counter(), []
    mosaic = np.full(inside.shape, DISPLAY_NODATA, dtype=np.int16)
    for src in datasets:
        crop = read_native_crop(src, bounds, domain, crs)
        if crop is None:
            continue
        valid = np.isin(crop.values, list(WORLD_CLASSES))
        if (crop.inside & (crop.values != 0) & ~valid).any():
            raise ValueError("Unknown WorldCover class code inside the pilot domain")
        native_counts.update(class_counts(crop.values[crop.inside & valid]))
        layer = display_crop(crop, valid, grid, crs, inside)
        take = (mosaic == DISPLAY_NODATA) & (layer != DISPLAY_NODATA)
        mosaic[take] = layer[take]
        used.append(src.name)
    counts10 = class_counts(mosaic[inside & (mosaic != DISPLAY_NODATA)])
    if not native_counts or not counts10:
        raise ValueError("No valid WorldCover cells in the pilot domain")
    return native_counts, counts10, mosaic, used


def save_reference_figure(preview, year2021, canopy, bounds, inside, crs, out_dir):
    aoi = "okwangwo"
    rgb = reflectance_rgb(*(preview[f"{aoi}_{band}"] for band in ("B04", "B03", "B02")))
    rgb[inside & (preview[aoi + "_n_obs"] == 0)] = 0.04
    rgb[~inside] = 0.85
    world_rgb = np.full(inside.shape + (3,), 0.85, dtype=np.float32)
    classes = sorted(set(np.unique(year2021)) & WORLD_CLASSES.keys())
    for label in classes:
        world_rgb[year2021 == label] = matplotlib.colors.to_rgb(WORLD_CLASSES[label][1])
    forest_cmap = plt.get_cmap("YlGn").copy()
    forest_cmap.set_bad("0.85")
    ext = (bounds[0], bounds[2], bounds[1], bounds[3])
    fig, axes = plt.subplots(1, 3, figsize=(13, 5.1))
    axes[0].imshow(rgb, extent=ext, interpolation="nearest")
    axes[1].imshow(world_rgb, extent=ext, interpolation="nearest")
    image = axes[2].imshow(np.ma.masked_equal(canopy, DISPLAY_NODATA), extent=ext,
                           cmap=forest_cmap, vmin=0, vmax=100, interpolation="nearest")
    titles = ("Sentinel-2 L2A reflectance\nNov 2023–Feb 2024", "ESA WorldCover 2021\nMapped classes, v200",
              "Hansen v1.12\nYear-2000 tree canopy (%)")
    for ax, title in zip(axes, titles):
        ax.set_title(title, fontsize=10)
        map_frame(ax, bounds, 1000)
    fig.colorbar(image, ax=axes[2], shrink=0.8, pad=0.025, label="Canopy closure (%)")
    handles = [Patch(fc=WORLD_CLASSES[label][1], label=WORLD_CLASSES[label][0]) for label in classes]
    handles.append(Patch(fc="0.85", label="Outside envelope / unavailable"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.13),
               ncol=min(5, len(handles)), title="WorldCover map classes", fontsize=8, title_fontsize=8)
    fig.suptitle("Reference products in the Okwangwo pilot window", fontsize=13, y=0.96)
    figure_caption(fig, f"Sources: Copernicus Sentinel-2 L2A via Planetary Computer; © ESA WorldCover project 2021 (CC BY 4.0); "
                        f"Hansen/UMD Global Forest Change v1.12. CRS {crs}; reference panels nearest-resampled for display. "
                        "Dates and class definitions differ. This is product context and gives no land-cover validation or change estimate.")
    save_qc_figure(fig, out_dir, "fig5_reference_data_comparison", bottom=0.27)


def main(suffix, retained_preview=False):
    comp_dir = PROJECT / "outputs/compositing"
    summary_path = comp_dir / f"compositing_summary_{suffix}.json"
    summary = None
    if retained_preview:
        reflectance_date = ARCHIVED_PREVIEW_DATE
        crs, res = "EPSG:32632", 10
        envelope_name = f"analytical_envelope_concave_{reflectance_date}.geojson"
        output_suffix = f"retained_{suffix}"
    else:
        run = json.loads((comp_dir / f"compositing_run_config_{suffix}.json").read_text(encoding="utf-8"))
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        if run["settings"] != summary["settings"] or not summary["footprint_completion"]["all_required_supplement_records_read"]:
            raise ValueError("The repeat's footprint or run settings are incomplete")
        reflectance_date = output_suffix = suffix
        crs, res = summary["crs"], summary["grid_resolution_m"]
        envelope_name = run["boundary_inputs_local_only"]["envelope"]
    npz_path = comp_dir / f"composite_crops_{reflectance_date}.npz"
    out_dir = PROJECT / "outputs/reference"
    out_dir.mkdir(parents=True, exist_ok=True)
    figure_dir = PROJECT / "outputs/figures" / f"stage3_{output_suffix}"
    envelope_path = PROJECT / "data/external/boundaries" / envelope_name
    envelope = gpd.read_file(envelope_path).to_crs(crs).geometry.iloc[0]
    accessed = dt.datetime.now(dt.timezone.utc).isoformat()
    rows, accessed_sources, example = [], {}, {}
    with np.load(npz_path, allow_pickle=False) as preview, rasterio.Env(**ENV), ExitStack() as stack:
        if str(preview["period"]) != "late_dry_season: 2023-11-01/2024-02-29":
            raise ValueError("Unexpected seasonal window in the reference figure input")
        world = {year: [stack.enter_context(rasterio.open(world_url(year, release, tile))) for tile in WORLD_TILES]
                 for year, release in WORLD_RELEASES.items()}
        hansen = {layer: stack.enter_context(rasterio.open(f"{HANSEN}/Hansen_GFC-2024-v1.12_{layer}_10N_000E.tif"))
                  for layer in HANSEN_LAYERS}
        for src in [raster for tiles in world.values() for raster in tiles] + list(hansen.values()):
            accessed_sources[src.name] = {"url": src.name, "crs": str(src.crs), "native_spacing": list(src.res),
                                           "nodata": src.nodata, "windows_read": []}

        for aoi in AOIS:
            bounds = preview[f"{aoi}_bounds"].tolist()
            if summary is not None and bounds != summary["aois"][aoi]["bounds_epsg32632"]:
                raise ValueError(f"Reference and reflectance bounds differ: {aoi}")
            domain = box(*bounds).intersection(envelope)
            inside = preview[f"{aoi}_inside"]
            grid = from_origin(bounds[0], bounds[3], res, res)
            expected_inside = geometry_mask([mapping(envelope)], inside.shape, grid, invert=True)
            if not np.array_equal(inside, expected_inside):
                raise ValueError(f"Reference envelope and reflectance mask differ: {aoi}")
            for year, datasets in world.items():
                source = f"esa_worldcover_{year}_{WORLD_RELEASES[year]}"
                native, display, mosaic, used = check_worldcover(datasets, bounds, domain, crs, grid, inside)
                n_native, n_display = sum(native.values()), sum(display.values())
                for label in sorted(native.keys() | display.keys()):
                    rows.append({"aoi": aoi, "source": source, "statistic": "class_fraction", "label": WORLD_CLASSES[label][0],
                                 "native_cell_count": native.get(label, 0), "native_denominator": n_native,
                                 "display_10m_cell_count": display.get(label, 0), "display_10m_denominator": n_display})
                for url in used:
                    accessed_sources[url]["windows_read"].append(aoi)
                if aoi == "okwangwo" and year == 2021:
                    example["world"] = mosaic

            data_mask = read_native_crop(hansen["datamask"], bounds, domain, crs)
            if data_mask is None:
                raise ValueError(f"Hansen datamask does not cover the pilot window: {aoi}")
            accessed_sources[hansen["datamask"].name]["windows_read"].append(aoi)
            for layer, upper in (("treecover2000", 100), ("lossyear", 24)):
                crop = read_native_crop(hansen[layer], bounds, domain, crs)
                if (crop is None or crop.crs != data_mask.crs or crop.grid != data_mask.grid
                        or crop.values.shape != data_mask.values.shape or not np.array_equal(crop.inside, data_mask.inside)):
                    raise ValueError(f"Hansen {layer} and datamask do not share the native grid: {aoi}")
                # Zeros in the land cells are valid canopy/loss product values.
                land = data_mask.values == 1
                if np.any(land & (crop.values > upper)):
                    raise ValueError(f"Unexpected Hansen {layer} value")
                aligned = display_crop(crop, land, grid, crs, inside)
                rows.append({"aoi": aoi, "source": f"hansen_gfc_v1.12_{layer}", "statistic": "valid_land_support",
                             "label": "Valid land cells using Hansen datamask", "native_cell_count": int((land & crop.inside).sum()),
                             "native_denominator": int(crop.inside.sum()), "display_10m_cell_count": int((aligned != DISPLAY_NODATA).sum()),
                             "display_10m_denominator": int(inside.sum())})
                accessed_sources[hansen[layer].name]["windows_read"].append(aoi)
                if aoi == "okwangwo" and layer == "treecover2000":
                    example["canopy"] = aligned
            print(f"{aoi}: WorldCover 2020/2021, Hansen canopy, loss-year and datamask window reads succeeded", flush=True)

        save_reference_figure(preview, example["world"], example["canopy"], preview["okwangwo_bounds"],
                              preview["okwangwo_inside"], crs, figure_dir)

    stats_path = out_dir / f"reference_window_stats_{output_suffix}.csv"
    with stats_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    record = {
        "date": suffix, "accessed_utc": accessed, "script": Path(__file__).relative_to(PROJECT).as_posix(),
        "script_sha256": sha256(Path(__file__)),
        "reference_module_sha256": sha256(PROJECT / "src/cross_river_gorilla/reference.py"),
        "inputs": {"summary_sha256": sha256(summary_path) if summary is not None else None,
                   "reflectance_date": reflectance_date, "retained_preview": retained_preview,
                   "npz": npz_path.name, "npz_sha256": sha256(npz_path), "envelope_sha256": sha256(envelope_path)},
        "statistics_sha256": sha256(stats_path), "sources": list(accessed_sources.values()),
        "independent_date_matched_reference_labels": 0,
        "jrc_access": [], "esri_export": {"export_ok": False, "attempted": False},
        "figures": [f"stage3_{output_suffix}/fig5_reference_data_comparison.png"],
        "scope": "Three purposive product window reads, no independent label, change estimate or map accuracy.",
    }
    (out_dir / f"reference_summary_{output_suffix}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"Verified source windows recorded in {stats_path.relative_to(PROJECT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True, help="Evidence filename suffix YYYYMMDD")
    parser.add_argument("--retained-preview", action="store_true",
                        help="Use the archived 20261125 preview for a separately named context comparison")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]{8}", args.date):
        parser.error("--date must be YYYYMMDD")
    main(args.date, args.retained_preview)
