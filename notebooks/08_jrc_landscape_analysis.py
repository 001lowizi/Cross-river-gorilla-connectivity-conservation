"""Run the 2020–2024 JRC TMF assessment using local, scanned inputs."""

import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
import pandas as pd
import pyproj
import rasterio
import scipy
import shapely
from rasterio.enums import ColorInterp
from rasterio.transform import Affine, from_origin

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from cross_river_gorilla.change_detection import EVENTS, MISSING, classify_events
from cross_river_gorilla.connectivity import pairwise_connectivity
from cross_river_gorilla.fragmentation import measure_patches, patch_metrics
from cross_river_gorilla.tmf_analysis import (
    CLASSES, FOREST, LANDSCAPE, MATRIX, SITE_IDS, SOURCE, VERSION, WDPCA, YEARS,
    Grid, block_sums, histogram, load_annual_tiles, read_mirror_receipt, read_regions, sha256, verify_preliminary,
)
from cross_river_gorilla.tmf_maps import condition_map, continuity_map, disturbance_map


DATA = PROJECT / "data"
GRAIN_FACTORS = (1, 3)
NEIGHBOURS = (4, 8)
MIN_PATCH_HA = (0, 0.5, 5)
HOTSPOT_DEGREES = 0.05
HOTSPOT_MIN_COVERAGE = 25


def save_csv(out, name, rows):
    pd.DataFrame(rows).to_csv(out / f"{name}.csv", index=False, float_format="%.8f")


def save_raster(out, name, values, grid, band_descriptions):
    with rasterio.open(out / f"{name}.tif", "w", driver="GTiff", dtype="uint8", nodata=MISSING,
                       crs="EPSG:4326", transform=grid.transform, height=grid.shape[0], width=grid.shape[1],
                       count=len(band_descriptions), tiled=True, compress="deflate", photometric="MINISBLACK") as dst:
        dst.colorinterp = (ColorInterp.gray,) + (ColorInterp.undefined,) * (dst.count - 1)
        dst.write(values.reshape(len(band_descriptions), *grid.shape))
        for band, description in enumerate(band_descriptions, start=1):
            dst.set_band_description(band, description)
        dst.update_tags(source="EC JRC", product=VERSION, data_portal=SOURCE)


def condition_table(layers, masks, valid, areas):
    for name, inside in masks.items():
        common = valid & inside
        for year, values in layers.items():
            raw, _ = histogram(values, areas, inside, len(CLASSES))
            counts, weighted = histogram(values, areas, common, len(CLASSES))
            total = weighted.sum()
            for code, label in CLASSES.items():
                yield {"area": name, "year": year, "code": code, "class": label,
                       "all_centres": int(inside.sum()), "cells_this_class_all_centres": raw[code],
                       "common_valid_cells": int(common.sum()), "common_valid_ha": total / 1e4,
                       "cells_common": counts[code], "class_ha_common": weighted[code] / 1e4,
                       "pct_valid_area": 100 * weighted[code] / total}


def change_products(out, layers, grid, masks, valid, areas):
    events_by_year = {
        year: classify_events(layers[year - 1], layers[year], valid) for year in YEARS[1:]
    }
    first = {code: np.zeros(grid.shape, dtype=np.uint8) for code in (1, 2, 3, 4)}
    for year, events in events_by_year.items():
        for code, initial in first.items():
            initial[(initial == 0) & (events == code)] = year - YEARS[0]

    endpoints = 10 * layers[2020] + layers[2024]
    endpoint_rows, annual_rows, unique_rows = [], [], []
    disturbed = (first[1] > 0) | (first[2] > 0)
    for name, inside in masks.items():
        common = valid & inside
        total = float(areas[common].sum())
        counts, weighted = histogram(endpoints, areas, common, 67)
        for old in range(1, 7):
            for new in range(1, 7):
                pair = 10 * old + new
                endpoint_rows.append({"area": name, "from_2020": old, "to_2024": new, "cells": counts[pair],
                                      "transition_ha": weighted[pair] / 1e4})
        for year, events in events_by_year.items():
            counts, weighted = histogram(events, areas, common, len(EVENTS))
            for code, label in EVENTS.items():
                annual_rows.append({"area": name, "from_year": year - 1, "to_year": year,
                                    "event_code": code, "event": label, "cells": counts[code],
                                    "event_ha": weighted[code] / 1e4})
        for code, affected in [(code, initial > 0) for code, initial in first.items()] + [("1 or 2", disturbed)]:
            selected = affected & common
            affected_area = float(areas[selected].sum())
            unique_rows.append({"area": name, "event_code": code,
                                "event": EVENTS[code] if code in EVENTS else "Degradation or deforestation",
                                "unique_cells": int(selected.sum()), "unique_ha": affected_area / 1e4,
                                "common_valid_ha": total / 1e4, "pct_valid_area": 100 * affected_area / total})

    save_csv(out, "endpoint_transitions", endpoint_rows)
    save_csv(out, "annual_transitions", annual_rows)
    save_csv(out, "interval_unique_change", unique_rows)
    save_raster(out, "endpoint_transitions_2020_2024", np.where(valid, endpoints, MISSING), grid,
                ["10 * 2020 class + 2024 class (255 not comparable)"])
    save_raster(out, "first_annual_change_2021_2024", np.stack([
        np.where(valid, initial, MISSING) for initial in first.values()
    ]), grid, [f"{EVENTS[code]}: 0 none, 1–4 = 2021–2024" for code in first])
    return first, disturbed


def hotspot_table(out, grid, areas, valid, disturbed):
    longitude, latitude = grid.centres()
    columns = np.floor(longitude / HOTSPOT_DEGREES).astype(int)
    rows = np.floor(latitude / HOTSPOT_DEGREES).astype(int)
    ncols = int(columns.max() - columns.min() + 1)
    ids = (rows[:, None] - rows.min()) * ncols + (columns[None, :] - columns.min())
    size = int(ids.max()) + 1
    _, valid_areas = histogram(ids, areas, valid, size)
    _, affected_areas = histogram(ids, areas, valid & disturbed, size)
    records = []
    rates = np.full(size, np.nan)
    for group in np.flatnonzero(valid_areas):
        row, col = divmod(group, ncols)
        west = (col + columns.min()) * HOTSPOT_DEGREES
        south = (row + rows.min()) * HOTSPOT_DEGREES
        block = Grid((1, 1), from_origin(west, south + HOTSPOT_DEGREES, HOTSPOT_DEGREES, HOTSPOT_DEGREES))
        coverage = 100 * valid_areas[group] / block.cell_areas()[0, 0]
        pct = 100 * affected_areas[group] / valid_areas[group]
        qualifies = bool(coverage >= HOTSPOT_MIN_COVERAGE)
        if qualifies:
            rates[group] = pct
        records.append({"west_lon": west, "south_lat": south, "valid_ha": valid_areas[group] / 1e4,
                        "percent_tile_covered": coverage, "degradation_or_deforestation_ha": affected_areas[group] / 1e4,
                        "percent_valid_area_affected": pct, "included_in_concentration_ranking": qualifies})
    records.sort(key=lambda x: (x["included_in_concentration_ranking"], x["percent_valid_area_affected"]), reverse=True)
    save_csv(out, "disturbance_concentration", records)
    return np.where(valid, rates[ids], np.nan)


def patch_products(out, layers, grid, regions, masks, valid):
    metrics, pairs, patch_inventory = [], [], []
    panels, support_records = {}, []
    for factor in GRAIN_FACTORS:
        valid_counts = block_sums(valid, factor)
        grain = Grid(valid_counts.shape, grid.transform * Affine.scale(factor))
        domains = masks if factor == 1 else {name: grain.mask(polygon) for name, polygon in regions.items()}
        # Use the same coarse-grid support for both endpoints and all forest definitions.
        support = domains[LANDSCAPE] & (valid_counts >= (factor ** 2 // 2 + 1))
        domains = {name: mask & support for name, mask in domains.items()}
        weights, faces = grain.cell_areas(), grain.face_lengths()
        site_masks = {name: domains[name] for name in SITE_IDS}
        site_memberships = np.sum(list(site_masks.values()), axis=0)
        if np.any(site_memberships > 1):
            raise ValueError(f"Overlapping site cell centres on {factor}× coarser grid")
        support_records.append({"factor": factor, "cells": int(support.sum()),
                                "geodesic_ha": float(weights[support].sum() / 1e4)})
        for year in (2020, 2024):
            for definition, codes in FOREST.items():
                votes = block_sums(valid & np.isin(layers[year], codes), factor)
                forest = 2 * votes > valid_counts
                for neighbours in NEIGHBOURS:
                    settings = {"year": year, "forest_definition": definition,
                                "grain_factor": factor, "nominal_grain_m": 30 * factor, "neighbours": neighbours}
                    for name, domain in domains.items():
                        patch_set = measure_patches(forest, domain, weights, faces, neighbours)
                        domain_area = float(weights[domain].sum())
                        main_grid = name == LANDSCAPE and factor == 1 and neighbours == 4
                        if main_grid:
                            for number in range(1, len(patch_set.area_m2)):
                                patch_inventory.append({**settings, "patch_id": number,
                                                        "area_ha": patch_set.area_m2[number] / 1e4,
                                                        "internal_edge_m": patch_set.edge_m[number]})
                        for limit in MIN_PATCH_HA:
                            keep = patch_set.retained(limit)
                            scenario = {**settings, "minimum_patch_ha": limit}
                            metrics.append({"area": name, **scenario, **patch_metrics(patch_set, domain_area, keep)})
                            if name == LANDSCAPE:
                                pairs.extend({**scenario, **row} for row in pairwise_connectivity(
                                    patch_set, keep, site_masks, weights,
                                ))
                            if main_grid and limit == 0.5 and definition in ("strict", "broad"):
                                display = np.where(support, 1, 0).astype(np.uint8)
                                display[keep[patch_set.labels]] = 2
                                if keep.any():
                                    largest = int(np.argmax(np.where(keep, patch_set.area_m2, -1)))
                                    display[patch_set.labels == largest] = 3
                                panels[year, definition] = display
    titles = {"strict": "Undisturbed TMF", "broad": "Undisturbed + degraded TMF"}
    panels = {f"{year} | {titles[name]}": values for (year, name), values in panels.items()}
    save_csv(out, "patch_metrics", metrics)
    save_csv(out, "continuous_forest_between_sites", pairs)
    save_csv(out, "native_patch_inventory", patch_inventory)
    return panels, support_records


def main(args):
    regions = read_regions(args.envelope, args.sites)
    layers, grid, sources = load_annual_tiles(args.cache, regions[LANDSCAPE], args.intermediate_mirror)
    mirror_records = None
    if args.verify_mirror:
        mirror_records = {year: read_mirror_receipt(args.verify_mirror, year) for year in (2020, 2024)}
        for record in mirror_records.values():
            if sha256(args.verify_mirror / record["filename"]) != record["sha256"]:
                raise ValueError("Endpoint mirror tile does not match its recorded download")
    audit = verify_preliminary(layers, grid, regions[LANDSCAPE], args.verify_mirror)
    print(f"Preliminary comparison reproduced: {audit['matches_preliminary']}; "
          f"endpoint valid cells: {audit['common_valid_endpoint_cells']:,}", flush=True)

    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    masks = {name: grid.mask(polygon) for name, polygon in regions.items()}
    masks = {name: inside & masks[LANDSCAPE] for name, inside in masks.items()}
    parts = np.sum([masks[name] for name in (*SITE_IDS, MATRIX)], axis=0)
    if not np.array_equal(parts, masks[LANDSCAPE]):
        raise ValueError("Working-site and matrix masks do not partition the native envelope")
    valid = masks[LANDSCAPE] & np.logical_and.reduce([layer != 0 for layer in layers.values()])
    for name, mask in masks.items():
        if not np.any(mask & valid):
            raise ValueError(f"No common TMF support for {name}")
    areas = grid.cell_areas()
    save_csv(out, "annual_forest_condition", condition_table(layers, masks, valid, areas))
    for year in (2020, 2024):
        save_raster(out, f"forest_condition_{year}", np.where(valid, layers[year], MISSING), grid,
                    [f"{year} Annual Change on common valid support (codes 1–6)"])
    first, disturbed = change_products(out, layers, grid, masks, valid, areas)
    rates = hotspot_table(out, grid, areas, valid, disturbed)
    panels, patch_support = patch_products(out, layers, grid, regions, masks, valid)
    condition_map(out / "forest_condition_2020_2024.png", layers, valid, grid, regions)
    disturbance_map(out / "disturbance_and_regrowth.png", first, rates, valid, grid, regions)
    continuity_map(out / "continuous_forest_patches.png", panels, grid, regions)
    site_query = urlencode({"where": "site_id IN (354003,36919,354002,20299)", "outFields": "*",
                           "returnGeometry": "true", "outSR": 4326, "f": "geojson"})
    manifest = {
        "product": VERSION, "producer": "European Commission Joint Research Centre", "source": SOURCE,
        "attribution": "Source: EC JRC; Vancutsem et al. (2021), https://doi.org/10.1126/sciadv.abe1603",
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "annual_sources": sources, "independent_mirror_sources": mirror_records,
        "annual_class_codes": CLASSES, "project_transition_codes": EVENTS, "output_raster_nodata": MISSING,
        "envelope": {"file": args.envelope.name, "sha256": sha256(args.envelope)},
        "working_sites": {"file": args.sites.name, "sha256": sha256(args.sites), "site_ids": SITE_IDS,
                          "source_query": f"{WDPCA}?{site_query}", "all_sites_clipped_to_envelope": True},
        "native_window": {"shape": grid.shape, "bounds": grid.bounds, "transform": list(grid.transform)[:6],
                          "median_cell_ha": float(np.median(areas) / 1e4), "common_valid_cells": int(valid.sum()),
                          "common_valid_ha": float(areas[valid].sum() / 1e4),
                          "excluded_cells": int(masks[LANDSCAPE].sum() - valid.sum()),
                          "all_cells_partition_by_site_and_matrix": True},
        "preliminary_reproduction": audit, "forest_definitions": FOREST, "patch_support": patch_support,
        "neighbours": NEIGHBOURS, "minimum_patch_ha": MIN_PATCH_HA,
        "concentration_grid": {"width_degrees": HOTSPOT_DEGREES, "min_coverage_pct": HOTSPOT_MIN_COVERAGE},
        "software": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                     "rasterio": rasterio.__version__, "gdal": rasterio.__gdal_version__, "shapely": shapely.__version__,
                     "pyproj": pyproj.__version__},
    }
    (out / "run_manifest.json").write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote JRC landscape products to {out}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=DATA / "raw/jrc_tmf/v1_2025/official")
    parser.add_argument("--envelope", type=Path, default=DATA / "external/boundaries/analytical_envelope_concave_20261125.geojson")
    parser.add_argument("--sites", type=Path, default=DATA / "external/boundaries/wdpca_working_boundaries_20261128.geojson")
    parser.add_argument("--verify-mirror", type=Path, help="Optional scanned Epoch mirror folder with its download manifest")
    parser.add_argument("--intermediate-mirror", type=Path, help="Use a scanned Epoch mirror only for missing intermediate years")
    parser.add_argument("--output", type=Path, default=PROJECT / "outputs/tmf_v1_2025")
    main(parser.parse_args())
