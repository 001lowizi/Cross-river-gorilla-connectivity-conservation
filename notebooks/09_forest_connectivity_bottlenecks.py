"""Measure forest-width persistence with the established JRC endpoints and site boundaries."""

import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import scipy
from rasterio.windows import Window

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from cross_river_gorilla.bottlenecks import limiting_route, square_width, width_persistence
from cross_river_gorilla.tmf_analysis import FOREST, LANDSCAPE, SITE_IDS, VERSION, Grid, read_regions, sha256
from cross_river_gorilla.tmf_maps import bottleneck_map


YEARS = (2020, 2024)
DEFINITIONS = ("strict", "broad")
THRESHOLDS = (1, 3, 5, 7, 11, 17, 25, 35)


def read_endpoints(directory, source, envelope):
    """Use the existing clipped endpoint TIFFs, including their common valid mask."""
    layers, fingerprints = {}, {}
    native = source["native_window"]
    for year in YEARS:
        path = directory / f"forest_condition_{year}.tif"
        with rasterio.open(path) as raster:
            if (not raster.crs or raster.crs.to_epsg() != 4326 or raster.count != 1
                    or raster.dtypes[0] != "uint8" or raster.nodata != source["output_raster_nodata"]
                    or list(raster.shape) != native["shape"] or list(raster.transform)[:6] != native["transform"]
                    or raster.tags().get("product") != VERSION):
                raise ValueError(f"Raster does not match the audited JRC endpoint grid: {path}")
            grid = Grid(raster.shape, raster.transform)
            values = raster.read(1, masked=True)
            mask = ~np.ma.getmaskarray(values)
            if mask.sum() != native["common_valid_cells"] or not np.all(np.isin(values.compressed(), range(1, 7))):
                raise ValueError(f"Raster does not match the audited JRC class support: {path}")
            if year == YEARS[0]:
                common = mask
            elif not np.array_equal(mask, common):
                raise ValueError("Endpoint valid masks differ")
            layers[year] = values.filled(0)
        fingerprints[year] = {"file": path.name, "sha256": sha256(path)}

    inside = grid.mask(envelope)
    if np.any(common & ~inside) or int(inside.sum() - common.sum()) != native["excluded_cells"]:
        raise ValueError("Endpoint support does not match the established envelope")
    return layers, grid, inside, common, fingerprints


def read_halo(tiles, source, grid, layers, inside, valid, radius):
    """Use known forest beyond the boundary for clearance only, on the same native grid."""
    context, supports = {}, []
    height, width = grid.shape
    core = (slice(radius, radius + height), slice(radius, radius + width))
    for year in YEARS:
        record = source["annual_sources"][str(year)]
        path = tiles / record["filename"]
        if path.stat().st_size != record["bytes"] or sha256(path) != record["sha256"]:
            raise ValueError(f"Halo input differs from the audited JRC tile: {path}")
        col, row, w, h = record["window_col_row_width_height"]
        with rasterio.open(path) as raw:
            native = Window(col, row, w, h)
            if (not raw.crs or raw.crs.to_epsg() != 4326 or (h, w) != grid.shape
                    or raw.window_transform(native) != grid.transform
                    or min(row, col) < radius or row + h + radius > raw.height or col + w + radius > raw.width):
                raise ValueError(f"The original JRC tile does not cover the aligned halo: {path}")
            window = Window(col - radius, row - radius, w + 2 * radius, h + 2 * radius)
            full = raw.read(1, window=window, masked=True).filled(0)
            if not np.array_equal(full[core][valid], layers[year][valid]):
                raise ValueError(f"Clipped endpoint values differ from the original JRC tile: {year}")
            context[year] = full
            supports.append((full >= 1) & (full <= 6))
    support = supports[0] & supports[1]
    support[core][inside] = valid[inside]
    return context, support, core


def check_baseline(path, primary):
    previous = pd.read_csv(path)
    previous = previous.query("grain_factor == 1 and neighbours == 4 and minimum_patch_ha == 0")
    for (year, definition), (scheduled, _) in primary.items():
        rows = previous[(previous.year == year) & (previous.forest_definition == definition)]
        old = {(r.area_a, r.area_b): bool(r.shares_continuous_patch) for r in rows.itertuples()}
        if len(rows) != 6 or old != scheduled[1].connected:
            raise ValueError(f"One-cell baseline does not match the previous JRC assessment: {year} {definition}")


def persistence_tables(primary, halo, metres_per_cell):
    details, totals = [], []
    for (year, definition), (scheduled, _) in primary.items():
        earlier = None
        for width, state in scheduled.items():
            contextual = halo[year, definition][width]
            strict = primary[year, "strict"][0][width].connected
            broad = primary[year, "broad"][0][width].connected
            lost = []
            for (a, b), connected in state.connected.items():
                pair = (a, b)
                gone = earlier is not None and earlier[pair] and not connected
                if gone:
                    lost.append(f"{a} – {b}")
                details.append({"year": year, "forest_definition": definition, "required_cells": width,
                                "approx_required_width_m": width * metres_per_cell, "area_a": a, "area_b": b,
                                "connected": connected, "lost_since_previous_threshold": gone,
                                "eligible_cells_a": state.contacts[a], "eligible_cells_b": state.contacts[b],
                                "connected_with_observed_halo": contextual.connected[pair],
                                "broad_only_at_same_threshold": broad[pair] and not strict[pair]})
            count = sum(state.connected.values())
            totals.append({"year": year, "forest_definition": definition, "required_cells": width,
                           "approx_required_width_m": width * metres_per_cell, "connected_pairs": count,
                           "retaining_proportion": count / len(state.connected),
                           "connected_pairs_with_observed_halo": sum(contextual.connected.values()),
                           "pairs_lost_since_previous_threshold": "; ".join(lost)})
            earlier = state.connected
    return details, totals


def locate_bottlenecks(widths, classes, limits, sites, grid, envelope_width, halo, strict_limits, metres_per_cell):
    pair_rows, locations, routes = [], [], []
    longitude, latitude = grid.centres()
    for (a, b), width in limits.items():
        edge_result = halo[width + 2].connected[a, b] if width else halo[1].connected[a, b]
        row = {"area_a": a, "area_b": b, "largest_supported_width_cells": width,
               "approx_largest_supported_width_m": width * metres_per_cell,
               "next_width_cells": width + 2 if width else 1,
               "next_width_connected_with_observed_halo": edge_result,
               "requires_degraded_for_this_width": width > strict_limits[a, b]}
        if not width:
            pair_rows.append({**row, "limiting_type": "no baseline connection", "sections": 0})
            continue
        route = limiting_route(widths, sites[a], sites[b], width)
        limiting_type = "between wider components" if route.wider_contact_a and route.wider_contact_b else "site contact"
        pair_rows.append({**row, "limiting_type": limiting_type, "wider_contact_a": route.wider_contact_a,
                          "wider_contact_b": route.wider_contact_b, "sections": len(route.sections),
                          "representative_path_uses_degraded_centres": bool(np.any(classes[tuple(route.cells.T)] == 2))})
        routes.append((width, route))
        for number, (kind, cells) in enumerate(route.sections, start=1):
            r, c = cells[len(cells) // 2]
            half_width = width // 2
            square = classes[r - half_width:r + half_width + 1, c - half_width:c + half_width + 1]
            locations.append({"area_a": a, "area_b": b, "section": number, "section_type": kind,
                              "limiting_width_cells": width, "approx_limiting_width_m": width * metres_per_cell,
                              "section_length_cells": len(cells), "row": r, "column": c,
                              "longitude": longitude[c], "latitude": latitude[r],
                              "centre_tmf_code": classes[r, c], "degraded_cells_in_square": int(np.count_nonzero(square == 2)),
                              "next_square_touches_envelope_edge": bool(np.any(envelope_width[tuple(cells.T)] < width + 2))})
    return pair_rows, locations, routes


def main(args):
    previous = args.tmf_outputs / "run_manifest.json"
    source = json.loads(previous.read_bytes())
    if source["product"] != VERSION:
        raise ValueError("Expected the established JRC TMF v1.2025 run")
    envelope_file = args.boundaries / source["envelope"]["file"]
    sites_file = args.boundaries / source["working_sites"]["file"]
    if sha256(envelope_file) != source["envelope"]["sha256"] or sha256(sites_file) != source["working_sites"]["sha256"]:
        raise ValueError("Use the same envelope and site geometries recorded in the JRC run manifest")
    regions = read_regions(envelope_file, sites_file)
    layers, grid, inside, valid, endpoints = read_endpoints(args.tmf_outputs, source, regions[LANDSCAPE])
    sites = {name: grid.mask(regions[name]) & valid for name in SITE_IDS}
    if np.any(np.sum(list(sites.values()), axis=0) > 1) or any(not mask.any() for mask in sites.values()):
        raise ValueError("Invalid working-site coverage on the native grid")

    ew, ns = grid.face_lengths()
    metres_per_cell = float(ns.mean())  # The shorter native cell side over this envelope.
    widths = {(year, definition): square_width(valid & np.isin(values, FOREST[definition]))
              for year, values in layers.items() for definition in DEFINITIONS}
    primary = {key: width_persistence(values, sites, THRESHOLDS) for key, values in widths.items()}
    check_baseline(args.tmf_outputs / "continuous_forest_between_sites.csv", primary)
    largest_test = max(THRESHOLDS[-1], max(max(limits.values()) + 2 for _, limits in primary.values()))
    radius = (largest_test - 1) // 2
    context, support, core = read_halo(args.direct_tiles, source, grid, layers, inside, valid, radius)

    halo = {}
    for year, definition in primary:
        _, limits = primary[year, definition]
        expanded_widths = square_width(support & np.isin(context[year], FOREST[definition]))
        inside_widths = np.where(valid, expanded_widths[core], 0)
        if np.any(inside_widths < widths[year, definition]):
            raise ValueError("Adding measured surroundings cannot reduce in-envelope clearance")
        check_widths = tuple(sorted(set(THRESHOLDS) | {w + 2 for w in limits.values() if w}))
        halo[year, definition], _ = width_persistence(inside_widths, sites, check_widths, refine=False)

    details, totals = persistence_tables(primary, halo, metres_per_cell)
    pair_rows, locations, map_routes = [], [], {}
    envelope_width = square_width(inside)
    for year, definition in primary:
        _, limits = primary[year, definition]
        _, strict_limits = primary[year, "strict"]
        rows, points, routes = locate_bottlenecks(
            widths[year, definition], layers[year], limits, sites, grid, envelope_width, halo[year, definition],
            strict_limits, metres_per_cell,
        )
        settings = {"year": year, "forest_definition": definition}
        pair_rows.extend({**settings, **row} for row in rows)
        locations.extend({**settings, **point} for point in points)
        map_routes[year, definition] = routes

    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    for filename, rows in (("pair_persistence", details), ("width_summary", totals),
                           ("pair_bottleneck_widths", pair_rows), ("bottleneck_locations", locations)):
        pd.DataFrame(rows).to_csv(out / f"{filename}.csv", index=False, float_format="%.6f")
    bottleneck_map(out / "forest_width_bottlenecks.png", layers, valid, grid, regions, map_routes, THRESHOLDS[-1])

    manifest = {
        "product": VERSION, "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_run_manifest_sha256": sha256(previous), "endpoints": endpoints,
        "direct_tiles_for_halo": {year: {field: source["annual_sources"][str(year)][field]
                                        for field in ("filename", "url", "sha256")} for year in YEARS},
        "envelope": source["envelope"], "working_sites": source["working_sites"],
        "grid": {"crs": "EPSG:4326", "shape": grid.shape, "transform": list(grid.transform)[:6],
                 "resolution_east_west_m": [float(ew.min()), float(ew.max())],
                 "resolution_north_south_m": [float(ns.min()), float(ns.max())],
                 "metres_per_cell_for_width_reports": metres_per_cell, "common_valid_cells": int(valid.sum()),
                 "excluded_inside_centres": int(inside.sum() - valid.sum()), "output_raster_nodata": source["output_raster_nodata"]},
        "forest_definitions": {name: FOREST[name] for name in DEFINITIONS},
        "thresholds_cells": THRESHOLDS, "thresholds_approx_width_m": [w * metres_per_cell for w in THRESHOLDS],
        "adjacency": 4, "minimum_patch_ha": 0, "one_cell_baseline_matches_previous": True,
        "halo_cells_on_each_side": radius, "halo_checked_up_to_width_cells": largest_test,
        "halo_applied_to": "Square clearance only; route centres and site contacts remain inside the common valid envelope",
        "software": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                     "rasterio": rasterio.__version__, "gdal": rasterio.__gdal_version__},
    }
    (out / "run_manifest.json").write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote forest-width results to {out}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tmf-outputs", type=Path, default=PROJECT / "outputs/tmf_v1_2025")
    parser.add_argument("--boundaries", type=Path, default=PROJECT / "data/external/boundaries")
    parser.add_argument("--direct-tiles", type=Path, default=PROJECT / "data/raw/jrc_tmf/v1_2025/official")
    parser.add_argument("--output", type=Path, default=PROJECT / "outputs/tmf_bottlenecks")
    main(parser.parse_args())
