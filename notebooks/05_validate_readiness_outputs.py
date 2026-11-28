"""Offline consistency checks for Stage-3 evidence, not map-accuracy validation.

Run after scripts 03 and 04. --local-caches also reconstructs each same-date
pilot record from the ignored base/recovery/northern caches, checks masks and
counts, and recomputes the three published preview medians. No network access,
classification, reference labels or ecological statistics are generated.

--retained-evidence checks only the dated previews and footprint table when
the original run manifests are unavailable.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import numpy as np
import pandas as pd
import rasterio
import yaml

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from cross_river_gorilla.pilot_completion import merge_primary_fallback, temporal_support
from cross_river_gorilla.preprocessing import masked_median

BANDS = ("B02", "B03", "B04", "B08", "B11", "B12")
PREVIEW_AOIS = ("afi_complex", "okwangwo", "matrix_east")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unsigned_url(url):
    query = parse_qs(urlsplit(url).query)
    require(not ({"sig", "se", "sp", "sv", "sr"} & set(query)), "Signed/credential-bearing URL in published source record")


def cached_record(path, bands, inside, aoi=None):
    with np.load(path, allow_pickle=False) as saved:
        prefix = aoi + "_" if aoi else ""
        return {"bands": {b: saved[prefix + b] for b in bands},
                "masks": {m: saved[prefix + "mask_" + m] for m in ("primary", "strict", "buffered")},
                "inside": inside, "cross_tile_diff": {}}


def check_footprint_table(completion):
    require(not completion.duplicated(["aoi", "date", "tile"]).any(), "Duplicate footprint completion")
    outside = completion["added_outside_base_raster_footprint"]
    within = completion["added_within_base_raster_footprint"]
    require((outside >= 0).all() and (within >= 0).all(), "Negative footprint counts")
    require((completion["primary_observations_added"] == outside + within).all(),
            "Footprint accounting does not sum")


def check_preview_geotiff(path, preview, aoi, crs, resolution):
    with rasterio.open(path) as src:
        require(str(src.crs) == crs and src.res == (resolution, resolution) and src.count == len(BANDS),
                f"Preview grid/band mismatch: {path.name}")
        require(list(src.bounds) == preview[aoi + "_bounds"].tolist(), f"Preview bounds mismatch: {path.name}")
        tags = src.tags()
        require(tags.get("purpose", "").startswith("Stage-3 QC preview"), "Missing preview-only tag")
        for i, band in enumerate(BANDS, 1):
            values = src.read(i, masked=True).astype(np.float32).filled(np.nan)
            np.testing.assert_allclose(values, preview[aoi + "_" + band], rtol=0, atol=0, equal_nan=True)
    return tags


def validate_retained_evidence(suffix):
    """Check surviving artifacts without claiming a replay of the historic run."""
    comp_dir = PROJECT / "outputs/compositing"
    config = yaml.safe_load((PROJECT / "config/project_config.yaml").read_text(encoding="utf-8"))
    settings = config["stage3_readiness"]
    resolution = settings["grid_resolution_m"]
    season = settings["periods"]["late_dry_season"]
    start, end = season["start"], season["end"]
    completion = pd.read_csv(comp_dir / f"compositing_footprint_completion_{suffix}.csv", dtype={"date": str})
    check_footprint_table(completion)
    late_dates = set(completion.loc[completion["date"].between(start, end), "date"])
    require(bool(late_dates), "No late dry-season dates in the retained footprint table")

    geotiffs = []
    with np.load(comp_dir / f"composite_crops_{suffix}.npz", allow_pickle=False) as preview:
        require(str(preview["period"]) == f"late_dry_season: {start}/{end}", "Preview seasonal support mismatch")
        for aoi in PREVIEW_AOIS:
            inside, counts = preview[aoi + "_inside"], preview[aoi + "_n_obs"]
            require(inside.dtype == bool and inside.ndim == 2 and inside.any(), f"Invalid envelope mask: {aoi}")
            require(counts.shape == inside.shape and np.issubdtype(counts.dtype, np.integer),
                    f"Invalid observation count grid: {aoi}")
            require((counts >= 0).all() and counts.max() <= len(late_dates) and not counts[~inside].any(),
                    f"Impossible observation counts: {aoi}")
            left, bottom, right, top = preview[aoi + "_bounds"]
            height, width = inside.shape
            require((right - left, top - bottom) == (width * resolution, height * resolution),
                    f"Preview dimensions do not match its bounds: {aoi}")
            usable = inside & (counts > 0)
            for band in BANDS:
                values = preview[aoi + "_" + band]
                require(values.shape == inside.shape and np.isfinite(values[usable]).all()
                        and np.isnan(values[~usable]).all(), f"Band and observation support differ: {aoi} {band}")

            path = comp_dir / f"preview_{aoi}_late_dry_season_{suffix}.tif"
            if path.is_file():
                tags = check_preview_geotiff(path, preview, aoi, config["crs"]["analysis"], resolution)
                dates = tags.get("acquisition_dates", "").split(",")
                require(tags.get("period_start") == start and tags.get("period_end") == end
                        and dates == sorted(set(dates)) and set(dates) <= late_dates and counts.max() <= len(dates),
                        f"Preview date support mismatch: {path.name}")
                geotiffs.append(aoi)

    print(f"Retained evidence {suffix}: {len(PREVIEW_AOIS)} NPZ windows, "
          f"{len(geotiffs)} matching GeoTIFF(s), {len(completion)} footprint rows checked.")
    missing = sorted(set(PREVIEW_AOIS) - set(geotiffs))
    if missing:
        print("GeoTIFFs absent for: " + ", ".join(missing))
    print("Full historical and reference validation require their original manifests and inputs.")
    return 0


def verify_local_records(summary, run, stats, suffix):
    """Rebuild one window at a time; verify QA counts and three preview medians."""
    import geopandas as gpd
    from rasterio.features import rasterize
    from rasterio.transform import from_origin
    from shapely.geometry import mapping

    settings = summary["settings"]
    bands = settings["bands"]["reflectance_10m"] + settings["bands"]["reflectance_20m"]
    base = PROJECT / settings["cache_path"] / run["cache_id"]
    recovery = PROJECT / run["base_recovery_cache"]
    north = PROJECT / run["northern_supplement_cache"]
    envelope_file = PROJECT / "data/external/boundaries" / run["boundary_inputs_local_only"]["envelope"]
    envelope = gpd.read_file(envelope_file).to_crs(summary["crs"]).geometry.iloc[0]
    try:
        recovery_rows = pd.read_csv(PROJECT / "outputs/compositing" / f"compositing_base_recovery_{suffix}.csv")
    except pd.errors.EmptyDataError:
        recovery_rows = pd.DataFrame(columns=["aoi", "date", "tile", "status"])
    checked_records, checked_composites = 0, 0
    for aoi, entry in summary["aois"].items():
        left, bottom, right, top = entry["bounds_epsg32632"]
        res = summary["grid_resolution_m"]
        shape = (round((top - bottom) / res), round((right - left) / res))
        inside = rasterize([(mapping(envelope), 1)], out_shape=shape,
                           transform=from_origin(left, top, res, res), dtype="uint8").astype(bool)
        require(int(inside.sum()) == entry["pixels_inside_envelope"], "Envelope denominator differs: " + aoi)
        records = {}
        for date in summary["dates_selected"]:
            meta = read_json(base / (date + ".json"))
            record = (cached_record(base / (date + ".npz"), bands, inside, aoi)
                      if aoi in meta["aois"] else None)
            rows = recovery_rows[(recovery_rows["aoi"] == aoi) & (recovery_rows["date"] == date)]
            supplements = [(recovery, row["tile"]) for _, row in rows.iterrows() if row["status"] == "ok"]
            supplements += [(north, tile) for tile in settings["footprint_completion"]["aoi_extra_tiles"].get(aoi, [])]
            for folder, tile in supplements:
                path = folder / f"{date}_{aoi}_{tile}.npz"
                m = read_json(path.with_suffix(".json"))
                if m["status"] != "ok":
                    continue
                require(sha256(path) == m["array_sha256"], "Supplement checksum mismatch")
                require(m["bounds"] == entry["bounds_epsg32632"], "Supplement grid mismatch")
                extra = cached_record(path, bands, inside)
                before = record["masks"]["primary"].copy() if record else np.zeros(shape, dtype=bool)
                merged, added = merge_primary_fallback(record, extra, bands)
                np.testing.assert_array_equal(merged["masks"]["primary"], before | extra["masks"]["primary"])
                require(int(merged["masks"]["primary"].sum()) == int(before.sum()) + added, "Duplicate same-date observations")
                if record:
                    for band in bands:
                        np.testing.assert_array_equal(merged["bands"][band][before], record["bands"][band][before])
                record = merged
            row = stats[(stats["aoi"] == aoi) & (stats["date"] == date)].iloc[0]
            if record is None:
                require(row["status"] == "no_readable_tile", "No-record status mismatch")
                continue
            require(row["status"] == "ok", "Assembled record status mismatch")
            primary = record["masks"]["primary"]
            require(not np.any(primary & ~inside), "Accepted observation outside envelope")
            for mode, accepted in record["masks"].items():
                require(not np.any(accepted & ~primary), "Sensitivity adds rejected primary pixels")
                require(np.isclose(float(accepted[inside].mean()), row["clear_" + mode], atol=0.00000051, rtol=0), "Per-date fraction mismatch")
            for band in bands:
                require(np.isfinite(record["bands"][band][primary]).all(), "Incomplete accepted spectral vector")
            records[date] = record
            checked_records += 1

        for period, spec in settings["periods"].items():
            windows = {"jan_feb": [1, 2]} if period.startswith("endpoint_") else settings["seasonal_windows"]
            for window, months in windows.items():
                key = period + "_" + window
                if key not in entry:
                    continue
                dates = sorted(d for d in records if spec["start"] <= d <= spec["end"] and int(d[5:7]) in months)
                result = entry[key]
                require(dates == result["acquisition_dates"], "Composite date support mismatch")
                for mode in ("primary", "strict", "buffered"):
                    counts = np.sum([records[d]["masks"][mode] for d in dates], axis=0)
                    require(int(counts.max()) <= len(dates), "Count exceeds unique acquisition dates")
                    measured = result["n_obs"] if mode == "primary" else result["sensitivity_n_obs"][mode]
                    values = counts[inside]
                    require(round(float(values.mean()), 2) == measured["mean"], "Mean observation count mismatch")
                    require(float(np.median(values)) == measured["median"], "Median observation count mismatch")
                    for percentile in (10, 90):
                        require(float(np.percentile(values, percentile)) == measured["p" + str(percentile)], "Observation count percentile mismatch")
                    for threshold in (1, 3, 5):
                        require(round(100 * float((values >= threshold).mean()), 2) == measured["pct_ge" + str(threshold)], "Coverage percentage mismatch")
                    require(int(values.min()) == measured["min"] and int(values.max()) == measured["max"], "Observation count range mismatch")
                support = temporal_support(dates, [records[d] for d in dates], inside,
                                           settings["composite"]["qc_min_observations"])
                require(support == result["temporal_support"], "Usable-date span/month support mismatch")
                checked_composites += 1
                if aoi in PREVIEW_AOIS and key == "late_dry_season_nov_feb":
                    comp = masked_median([records[d] for d in dates])
                    with np.load(PROJECT / "outputs/compositing" / f"composite_crops_{suffix}.npz", allow_pickle=False) as preview:
                        np.testing.assert_array_equal(comp["n_obs"], preview[aoi + "_n_obs"])
                        for band in bands:
                            np.testing.assert_allclose(comp["bands"][band], preview[aoi + "_" + band], rtol=0, atol=0, equal_nan=True)
    return {"same_date_records_checked": checked_records, "period_window_composites_checked": checked_composites,
            "preview_medians_recomputed": 3}


def main(suffix=None, local_caches=False):
    comp_dir, ref_dir = PROJECT / "outputs/compositing", PROJECT / "outputs/reference"
    if suffix is None:
        summaries = sorted(comp_dir.glob("compositing_summary_*.json"))
        if not summaries:
            print(f"Full validation requires a compositing_summary_*.json in {comp_dir}", file=sys.stderr)
            return 1
        suffix = summaries[-1].stem.rsplit("_", 1)[-1]
    summary_path = comp_dir / f"compositing_summary_{suffix}.json"
    if not summary_path.is_file():
        print(f"Full validation requires {summary_path}", file=sys.stderr)
        return 1
    summary = read_json(summary_path)
    run = read_json(comp_dir / f"compositing_run_config_{suffix}.json")
    cfg = yaml.safe_load((PROJECT / "config/project_config.yaml").read_text(encoding="utf-8"))
    expected_settings = cfg["stage3_readiness"]
    override = run.get("dates_per_month_override")
    if override is not None:
        require(type(override) is int and 1 <= override <= expected_settings["date_sampling"]["max_dates_per_month"],
                "Run exceeds the configured monthly sampling cap")
        expected_settings["date_sampling"]["max_dates_per_month"] = override
    require(summary["settings"] == run["settings"] == expected_settings, "Run/settings mismatch")
    require(run["script_sha256"] == sha256(PROJECT / summary["script"]), "Reflectance script changed since evidence was produced")
    require(run["preprocessing_sha256"] == sha256(PROJECT / "src/cross_river_gorilla/preprocessing.py"), "Preprocessing hash mismatch")
    require(run["completion_helper_sha256"] == sha256(PROJECT / "src/cross_river_gorilla/pilot_completion.py"), "Completion-helper hash mismatch")
    require(run["catalogue_sha256"] == sha256(PROJECT / run["catalogue"]), "Catalogue checksum mismatch")
    require(run["mask_buffer_halo_m"] >= 60 and summary["crs"] == cfg["crs"]["analysis"], "CRS/halo mismatch")
    dates, aois = summary["dates_selected"], list(summary["aois"])
    require(dates == sorted(set(dates)), "Duplicate/nonchronological selected dates")
    stats = pd.read_csv(comp_dir / f"compositing_date_stats_{suffix}.csv")
    require(not stats.duplicated(["aoi", "date"]).any(), "Duplicate AOI/date QC records")
    require(set(zip(stats["aoi"], stats["date"])) == {(a, d) for a in aois for d in dates}, "Missing/extra AOI/date accounting")
    require(len(stats) == summary["records_expected"] and int((stats["status"] == "ok").sum()) == summary["records_ok"], "Record totals mismatch")
    ok = stats[stats["status"] == "ok"]
    for mode in ("primary", "strict", "buffered"):
        require(ok["clear_" + mode].between(0, 1).all(), "QA fraction outside [0,1]")
    require((ok["clear_strict"] <= ok["clear_primary"]).all() and (ok["clear_buffered"] <= ok["clear_primary"]).all(), "Sensitivity count exceeds primary")
    completion = pd.read_csv(comp_dir / f"compositing_footprint_completion_{suffix}.csv")
    check_footprint_table(completion)
    for key in ("primary_observations_added", "added_outside_base_raster_footprint", "added_within_base_raster_footprint"):
        require(int(completion[key].sum()) == summary["footprint_completion"][key], "Footprint completion total mismatch")

    sources = pd.read_csv(comp_dir / f"compositing_data_sources_{suffix}.csv")
    for _, row in sources.iterrows():
        unsigned_url(row["product_metadata_url"])
        for url in json.loads(row["asset_urls_unsigned"]).values():
            unsigned_url(url)
        require(len(row["product_metadata_sha256"]) == 64 and float(row["quantification"]) > 0, "Missing radiometry provenance")
    preview_checks = []
    with np.load(comp_dir / f"composite_crops_{suffix}.npz", allow_pickle=False) as preview:
        require(str(preview["period"]) == "late_dry_season: 2023-11-01/2024-02-29", "Preview seasonal support mismatch")
        for aoi in PREVIEW_AOIS:
            path = comp_dir / f"preview_{aoi}_late_dry_season_{suffix}.tif"
            require(preview[aoi + "_bounds"].tolist() == summary["aois"][aoi]["bounds_epsg32632"], "Preview bounds mismatch")
            check_preview_geotiff(path, preview, aoi, summary["crs"], summary["grid_resolution_m"])
            preview_checks.append({"file": path.name, "bytes": path.stat().st_size, "sha256": sha256(path)})

    reference_path = ref_dir / f"reference_summary_{suffix}.json"
    reference = read_json(reference_path)
    require(reference["script_sha256"] == sha256(PROJECT / reference["script"]), "Reference script changed since execution")
    require(reference["reference_module_sha256"] == sha256(PROJECT / "src/cross_river_gorilla/reference.py"), "Reference-reader hash mismatch")
    require(reference["inputs"]["summary_sha256"] == sha256(summary_path), "Reference used a different reflectance summary")
    require(reference["inputs"]["npz_sha256"] == sha256(comp_dir / reference["inputs"]["npz"]), "Reference preview checksum mismatch")
    require(reference["independent_date_matched_reference_labels"] == 0, "Unexpected reference-label/accuracy claim")
    native_path = ref_dir / f"reference_window_stats_{suffix}.csv"
    if "statistics_sha256" in reference:
        require(reference["statistics_sha256"] == sha256(native_path), "Reference statistics checksum mismatch")
    native_stats = pd.read_csv(native_path)
    for _, group in native_stats[native_stats["statistic"] == "class_fraction"].groupby(["aoi", "source"]):
        for grain in ("native", "display_10m"):
            require(group[grain + "_denominator"].nunique() == 1, "Inconsistent class denominator")
            denominator = int(group[grain + "_denominator"].iloc[0])
            require(int(group[grain + "_cell_count"].sum()) == denominator, "Class counts do not sum to valid-support denominator")
    require(all(r["raster_pixels_read"] == 0 for r in reference["jrc_access"]), "Header-only JRC evidence mislabelled")
    esri = reference["esri_export"]
    if esri.get("export_ok"):
        path = PROJECT / esri["local_cache_file"]
        require(path.is_relative_to(PROJECT / "data/interim"), "Esri context escaped the ignored local cache")
        require(sha256(path) == esri["image_sha256"], "Local Esri context checksum mismatch")
    for name in reference["figures"] + summary["figures"]:
        require((PROJECT / "outputs/figures" / name).exists(), "Missing QC figure: " + name)

    local = verify_local_records(summary, run, stats, suffix) if local_caches else {"status": "not requested"}
    output = {
        "checked_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "evidence_suffix": suffix,
        "status": "passed", "purpose": "Offline software/output consistency, NOT scientific classification accuracy",
        "unique_selected_dates": len(dates), "purposive_windows": len(aois),
        "aoi_date_records": len(stats), "readable_aoi_date_records": summary["records_ok"],
        "distinct_sentinel_tile_date_products_read": int(sources[["date", "tile"]].drop_duplicates().shape[0]),
        "active_read_failures": len(summary["failures"]),
        "independent_date_matched_reference_labels": 0, "preview_files": preview_checks,
        "checks": ["current script/config/module/catalogue hashes", "unique AOI/date accounting",
                   "same-date observation counts and sensitivity subsets", "geometric versus rejected-pixel completion totals",
                   "unsigned source URLs and recorded XML radiometry", "GeoTIFF/NPZ preview equality",
                   "native versus display class denominators", "reference-input checksums",
                   "header-only JRC access and local-only Esri imagery", "QC figure existence"],
        "local_cache_checks": local,
    }
    out_dir = PROJECT / "outputs/reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"stage3_output_validation_{suffix}.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"Stage-3 offline consistency passed: {len(stats)} AOI/date records; {local}. No map accuracy claimed.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", help="Evidence filename suffix YYYYMMDD (default: latest)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--local-caches", action="store_true", help="Also reconstruct ignored local pilot records and preview medians")
    mode.add_argument("--retained-evidence", action="store_true", help="Only check the saved preview grids and footprint accounting")
    args = parser.parse_args()
    if args.retained_evidence:
        if not args.date:
            parser.error("--retained-evidence requires --date YYYYMMDD")
        sys.exit(validate_retained_evidence(args.date))
    sys.exit(main(args.date, args.local_caches))
