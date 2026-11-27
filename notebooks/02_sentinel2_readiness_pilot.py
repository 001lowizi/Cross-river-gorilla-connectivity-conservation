"""Stage 2 prep, step 2: Sentinel-2 L2A readiness pilot (no classification, no full downloads).

Run from the workspace root:

    .\\.venv\\Scripts\\python.exe "habitat conservation/cross-river-gorilla-forest-connectivity/notebooks/02_sentinel2_readiness_pilot.py"

What it does (per docs/next task.md section 5)
----------------------------------------------
1. Uses the existing full-period catalogue audit
   (C:\\...\\Temp\\opencode\\habitat_research\\s2_l2a_catalogue_2020_2024.csv, 1,466 L2A
   records) — the task says do NOT re-search the full catalogue. (If the file is
   missing, one paginated Planetary Computer STAC search rebuilds it.)
2. Picks up to 4 representative dates per year (all-four-tile days first, then
   lowest scene cloud cover) and reads ONLY the SCL band in a 256 m window around
   each of the 6 pilot sample points, via SAS-signed COG range reads. Nothing is
   downloaded in full.
3. Applies the cloud/shadow mask (reject SCL 0,1,3,8,9,10) and reports per-pixel
   valid-observation counts per date at each point, plus an exact per-pixel
   valid-observation count stack for one worked example point.
4. Seam check: which of T32NMM/NMN/NNM/NNN contains each point, and per-year
   counts of dates with all four tiles present (metadata only).
5. Seasonal test: monthly counts of clear (<=20% cloud) days for 2020 vs 2024
   → feeds the "5 annual maps vs endpoint comparison" recommendation.

Outputs
-------
outputs/pilot/s2_pilot_valid_counts_<date>.csv
outputs/pilot/s2_pilot_monthly_yield_<date>.csv
outputs/pilot/s2_pilot_summary_<date>.json

Access notes
------------
- No Copernicus CDSE credentials exist in this environment (root .env has only
  WEKEO/CDS/EWDS keys), so pixel data comes from Planetary Computer STAC with
  SAS-signed URLs; CDSE OData was used earlier for catalogue metadata only.
- pystac_client / planetary_computer are NOT installed in the root venv; this
  script uses plain `requests` so the root environment is not modified.
- Windows: rasterio opens the signed URL and reads a small window (no scene
  download). SCL assets are 20 m, UTM EPSG:32632 — bounds are transformed from
  EPSG:4326 to the raster CRS before building the window.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import requests
from pyproj import Transformer
from rasterio.windows import from_bounds

# ---------------------------------------------------------------- paths
PROJECT = Path(__file__).resolve().parents[1]
BOUNDARY_DIR = PROJECT / "data" / "external" / "boundaries"
PILOT_DIR = PROJECT / "outputs" / "pilot"
PILOT_DIR.mkdir(parents=True, exist_ok=True)
RUN_DATE = dt.date.today().isoformat().replace("-", "")

STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
SIGN_URL = "https://planetarycomputer.microsoft.com/api/sas/v1/sign"
COLLECTION = "sentinel-2-l2a"
TILES = ["T32NMM", "T32NMN", "T32NNM", "T32NNN"]

# SCL classes rejected as non-clear for a woody-cover observation
MASK_CLASSES = {0, 1, 3, 8, 9, 10}  # no data, saturated/defective, cloud shadow,
# cloud medium, cloud high, thin cirrus. (4 vegetation, 5 bare, 6 water,
# 7 unclassified kept; 12 reserved/snow not expected here)

WINDOW_M = 256          # box around each sample point (metres)
MAX_DATES_PER_YEAR = 4  # representative dates per year actually read (pilot scale)
CLEAR_CLOUD_PCT = 20.0  # threshold for the seasonal yield proxy
TEMP_CATALOGUE = Path(r"C:\Users\lowizi\AppData\Local\Temp\opencode\habitat_research\s2_l2a_catalogue_2020_2024.csv")

_TILE_RE = re.compile(r"(T32N?[A-Z]{2,3})")


def log(msg: str) -> None:
    print(msg, flush=True)


# ---------------------------------------------------------------- 1. catalogue
def load_catalogue(bbox: list[float]) -> pd.DataFrame:
    """Return a normalised catalogue with columns:
    date (YYYY-MM-DD), tile, cloud_cover, name (product name).
    Prefers the existing audit (no full re-search)."""
    if TEMP_CATALOGUE.exists():
        raw = pd.read_csv(TEMP_CATALOGUE)
        df = pd.DataFrame({
            "date": pd.to_datetime(raw["date"]).dt.strftime("%Y-%m-%d"),
            "tile": raw["tile"],
            "cloud_cover": raw["cloud_cover_pct"].astype(float),
            "name": raw["name"],
            "year": raw["year"].astype(int),
        })
        log(f"Catalogue: reused existing audit ({len(df)} rows, {df['date'].nunique()} days)")
        return df

    log("Catalogue: existing audit not found -> one paginated STAC search")
    rows, token = [], None
    while True:
        body = {
            "collections": [COLLECTION],
            "bbox": bbox,
            "datetime": "2020-01-01T00:00:00Z/2024-12-31T23:59:59Z",
            "limit": 1000,
        }
        if token:
            body["token"] = token
        r = requests.post(f"{STAC_URL}/search", json=body, timeout=120)
        r.raise_for_status()
        page = r.json()
        for it in page.get("features", []):
            props = it["properties"]
            m = _TILE_RE.search(it["id"])
            when = (props.get("datetime") or props.get("start_datetime") or "")[:10]
            rows.append({
                "date": when,
                "tile": m.group(1) if m else "",
                "cloud_cover": props.get("eo:cloud_cover"),
                "name": it["id"],
                "year": int(when[:4]) if when else None,
            })
        token = page.get("context", {}).get("next") or page.get("next")
        if not token:
            break
    df = pd.DataFrame(rows)
    log(f"Catalogue: searched {len(df)} rows")
    return df


def representative_dates(cat: pd.DataFrame) -> dict[int, list[dict]]:
    """Up to MAX_DATES_PER_YEAR per year: days with all four MGRS tiles first,
    then lowest scene cloud cover. Metadata only."""
    daily = (cat.groupby(["year", "date"])
                .agg(n_tiles=("tile", "nunique"),
                     min_cloud=("cloud_cover", "min"))
                .reset_index())
    daily["rank_score"] = (daily["n_tiles"] < 4).astype(int) * 1000 + daily["min_cloud"]
    picks: dict[int, list[dict]] = {}
    for year in sorted(daily["year"].unique()):
        d = daily[daily["year"] == year].sort_values("rank_score").head(MAX_DATES_PER_YEAR)
        picks[int(year)] = [
            {"day": r["date"], "n_tiles": int(r["n_tiles"]), "min_cloud": float(r["min_cloud"])}
            for _, r in d.iterrows()
        ]
    return picks


# ---------------------------------------------------------------- 2. window reads
import time

_sign_cache: dict[str, str] = {}          # unsigned href -> signed href (valid ~1 h)
_sign_fail_until = 0.0                    # monotonic time; set when we see 429


def sign(href: str) -> str:
    """Sign one asset href, caching the result. The PC SAS endpoint rate-limits
    (HTTP 429) when called per-point-per-date, so we sign once per asset and
    back off when throttled."""
    global _sign_fail_until
    if href in _sign_cache:
        return _sign_cache[href]
    delay = 1.0
    for attempt in range(6):
        now = time.monotonic()
        if now < _sign_fail_until:
            time.sleep(_sign_fail_until - now)
        try:
            r = requests.get(SIGN_URL, params={"href": href}, timeout=60)
            if r.status_code == 429:
                wait = min(60.0, delay * 4)
                _sign_fail_until = time.monotonic() + wait
                log(f"  (SAS 429: backing off {wait:.0f}s)")
                time.sleep(wait)
                delay *= 2
                continue
            r.raise_for_status()
            signed = r.json()["href"]
            _sign_cache[href] = signed
            return signed
        except requests.HTTPError:
            time.sleep(delay)
            delay *= 2
    raise RuntimeError(f"could not sign after retries: {href[:120]}")


_item_cache: dict[tuple[str, str], dict] = {}
BBOX: list[float] = []  # set in main() from the envelope


def pc_item_for(date: str, tile: str) -> dict | None:
    """Resolve the Planetary Computer STAC item for a (date, MGRS tile) pair.
    The bbox filter is required: an unbounded date search returns the first 100
    items worldwide, which do not cover our tiles."""
    key = (date, tile)
    if key in _item_cache:
        return _item_cache[key]
    r = requests.post(
        f"{STAC_URL}/search",
        json={"collections": [COLLECTION],
              "bbox": BBOX or [8.8, 6.0, 9.4, 6.5],
              "datetime": f"{date}T00:00:00Z/{date}T23:59:59Z", "limit": 100},
        timeout=60,
    )
    r.raise_for_status()
    feats = r.json().get("features", [])
    item = None
    for f in feats:
        if tile in f["id"]:
            item = f
            break
    _item_cache[key] = item
    return item


def _window_for(src, lon: float, lat: float):
    """UTM window (rasterio Window) for a WINDOW_M box around (lon, lat).
    Assets are EPSG:32632: transform degrees -> raster CRS first (this was the
    earlier zero-size-window bug: degrees were passed against a UTM transform)."""
    tf = Transformer.from_crs("EPSG:4326", src.crs, always_xy=True)
    dlat = (WINDOW_M / 2) / 110_540.0
    dlon = (WINDOW_M / 2) / (111_320.0 * np.cos(np.deg2rad(lat)))
    xs, ys = tf.transform([lon - dlon, lon + dlon], [lat - dlat, lat + dlat])
    return from_bounds(min(xs), min(ys), max(xs), max(ys), src.transform)


def read_scl_window(item: dict, lon: float, lat: float) -> np.ndarray | None:
    signed = sign(item["assets"]["SCL"]["href"])
    with rasterio.open(signed) as src:
        w = _window_for(src, lon, lat)
        return src.read(1, window=w, boundless=True, fill_value=0)


_scene_cache: dict[tuple[str, float, float], bool] = {}


def point_in_scene(item: dict, lon: float, lat: float) -> bool:
    """Footprint test, cached per (item, point): the same test repeats across dates."""
    key = (item["id"], round(lon, 6), round(lat, 6))
    if key in _scene_cache:
        return _scene_cache[key]
    signed = sign(item["assets"]["SCL"]["href"])
    with rasterio.open(signed) as src:
        tf = Transformer.from_crs("EPSG:4326", src.crs, always_xy=True)
        x, y = tf.transform(lon, lat)
        b = src.bounds
        inside = b.left <= x <= b.right and b.bottom <= y <= b.top
    _scene_cache[key] = inside
    return inside


# ---------------------------------------------------------------- main
def main() -> int:
    env_path = sorted(BOUNDARY_DIR.glob("analytical_envelope_concave_*.geojson"))[-1]
    pts_path = sorted(BOUNDARY_DIR.glob("pilot_sample_points_*.geojson"))[-1]
    env = gpd.read_file(env_path)
    pts = gpd.read_file(pts_path)
    bbox = [round(float(v), 5) for v in env.total_bounds]
    global BBOX
    BBOX = bbox
    log(f"Envelope: {env_path.name} bbox={bbox}")

    cat = load_catalogue(bbox)
    picks = representative_dates(cat)

    coords = {r["point_id"]: (r.geometry.x, r.geometry.y) for _, r in pts.iterrows()}

    # ---- point -> MGRS tile (footprint test against one item per tile)
    log("\nPoint -> MGRS tile footprint test:")
    point_tiles: dict[str, str] = {pid: "" for pid in coords}
    probe_items = {}
    for tile in TILES:
        sub = cat[cat["tile"] == tile]
        if len(sub):
            day = sub.sort_values("cloud_cover").iloc[0]["date"]
            it = pc_item_for(day, tile)
            if it:
                probe_items[tile] = it
    for pid, (lon, lat) in coords.items():
        for tile, it in probe_items.items():
            try:
                if point_in_scene(it, lon, lat):
                    point_tiles[pid] = tile
                    break
            except Exception as e:  # noqa: BLE001
                log(f"  !! footprint test failed {pid} {tile}: {type(e).__name__}")
        log(f"  {pid:14s} -> {point_tiles[pid] or 'NOT in any probed tile'}")

    # ---- per-date SCL window reads
    records, month_rows, seam_rows = [], [], []
    date_counter = 0

    # seam + seasonal metadata tables (whole period, metadata only)
    cat_days = (cat.groupby(["year", "date"])
                   .agg(n_tiles=("tile", "nunique"), min_cloud=("cloud_cover", "min"))
                   .reset_index())
    cat_days["all_four"] = cat_days["n_tiles"] >= 4
    cat_days["clear"] = cat_days["min_cloud"] <= CLEAR_CLOUD_PCT
    for _, r in cat_days.iterrows():
        seam_rows.append({"year": int(r["year"]), "day": r["date"],
                          "n_tiles": int(r["n_tiles"]), "all_four": bool(r["all_four"]),
                          "min_cloud": float(r["min_cloud"])})
    cat_days["month"] = pd.to_datetime(cat_days["date"]).dt.month
    for (year, month), g in cat_days.groupby(["year", "month"]):
        month_rows.append({
            "year": int(year), "month": int(month),
            "days_all4_clear": int((g["all_four"] & g["clear"]).sum()),
            "days_any_clear": int(g["clear"].sum()),
            "days_observed": int(len(g)),
        })

    for year in sorted(picks):
        for p in picks[year]:
            # resolve one item per distinct point-tile for this date
            wanted = sorted({t for t in point_tiles.values() if t})
            items: dict[str, dict] = {}
            for tile in wanted:
                it = pc_item_for(p["day"], tile)
                if it is not None:
                    items[tile] = it
            if not items:
                log(f"  !! no PC item for {p['day']} (tiles {wanted})")
                continue
            date_counter += 1
            any_read = False
            for pid, (lon, lat) in coords.items():
                ptile = point_tiles.get(pid, "")
                item = items.get(ptile) or next(iter(items.values()))
                m = _TILE_RE.search(item["id"])
                item_tile = m.group(1) if m else "?"
                try:
                    if not point_in_scene(item, lon, lat):
                        records.append({
                            "year": year, "date": p["day"], "point_id": pid,
                            "item_id": item["id"], "point_tile": ptile,
                            "item_tile": item_tile, "n_tiles_day": p["n_tiles"],
                            "min_cloud": p["min_cloud"], "window_pixels": 0,
                            "valid_pixels": 0, "valid_fraction": None,
                            "valid_pixels_strict": 0, "valid_fraction_strict": None,
                            "in_scene": False, "scl_classes": "",
                            "scl_class_counts": "",
                        })
                        continue
                    arr = read_scl_window(item, lon, lat)
                except Exception as e:  # noqa: BLE001 - pilot: record and continue
                    log(f"  !! read failed {p['day']} {pid}: {type(e).__name__}: {e}")
                    continue
                if arr is None or arr.size == 0:
                    continue
                cls, cnt = np.unique(arr, return_counts=True)
                class_counts = {int(c): int(n) for c, n in zip(cls, cnt)}
                # primary mask: reject ESA cloud/shadow/cirrus/nodata classes
                valid = int(sum(n for c, n in class_counts.items()
                                if c not in MASK_CLASSES and c > 0))
                # strict mask: additionally reject ambiguous SCL 2 (dark area) and
                # 7 (unclassified) — sensitivity reported alongside primary
                strict = int(sum(n for c, n in class_counts.items() if c in (4, 5, 6, 11)))
                total = int(arr.size)
                records.append({
                    "year": year, "date": p["day"], "point_id": pid,
                    "item_id": item["id"], "point_tile": ptile,
                    "item_tile": item_tile, "n_tiles_day": p["n_tiles"],
                    "min_cloud": p["min_cloud"], "window_pixels": total,
                    "valid_pixels": valid,
                    "valid_fraction": round(valid / total, 4) if total else None,
                    "valid_pixels_strict": strict,
                    "valid_fraction_strict": round(strict / total, 4) if total else None,
                    "in_scene": True,
                    "scl_classes": ",".join(str(int(c)) for c in np.unique(arr)),
                    "scl_class_counts": json.dumps(class_counts),
                })
                any_read = True
            log(f"  read {p['day']} (day tiles={p['n_tiles']}, cloud {p['min_cloud']:.1f}%) "
                f"items={sorted(items)} in_scene_reads={any_read} -> {date_counter} dates done")

    df = pd.DataFrame(records)
    out_csv = PILOT_DIR / f"s2_pilot_valid_counts_{RUN_DATE}.csv"
    df.to_csv(out_csv, index=False, encoding="utf-8")
    log(f"\nWrote {out_csv.relative_to(PROJECT)} ({len(df)} rows)")
    if not len(df):
        log("ERROR: no successful reads — aborting before summary.")
        return 1

    mdf = pd.DataFrame(month_rows)
    mdf.to_csv(PILOT_DIR / f"s2_pilot_monthly_yield_{RUN_DATE}.csv", index=False, encoding="utf-8")
    pd.DataFrame(seam_rows).to_csv(PILOT_DIR / f"s2_pilot_seam_days_{RUN_DATE}.csv",
                                   index=False, encoding="utf-8")

    # ---- per-point summary
    per_point = []
    for pid, g in df[df["in_scene"]].groupby("point_id"):
        per_point.append({
            "point_id": pid,
            "tile": point_tiles.get(pid, ""),
            "n_dates_read_in_scene": int(len(g)),
            "mean_valid_fraction": round(float(g["valid_fraction"].mean()), 4) if len(g) else None,
            "mean_valid_fraction_strict": (round(float(g["valid_fraction_strict"].mean()), 4)
                                           if len(g) and "valid_fraction_strict" in g else None),
            "valid_pixels_by_date": {r.date: int(r.valid_pixels) for r in g.itertuples()},
        })

    # ---- exact per-pixel valid-observation counts (worked example, all read dates)
    worked_example = None
    pid_ex = "matrix_east"
    if pid_ex in coords and len(df):
        sums, n = None, 0
        ex = df[(df["point_id"] == pid_ex) & df["in_scene"]]
        for date in sorted(ex["date"].unique()):
            row = ex[ex["date"] == date].iloc[0]
            item = pc_item_for(date, row["item_tile"])
            if item is None:
                continue
            try:
                arr = read_scl_window(item, *coords[pid_ex])
            except Exception:  # noqa: BLE001
                continue
            valid = (~np.isin(arr, list(MASK_CLASSES)) & (arr > 0)).astype(np.uint8)
            sums = valid if sums is None else sums + valid
            n += 1
        if sums is not None:
            worked_example = {
                "point_id": pid_ex, "n_dates": n,
                "pixels": int(sums.size),
                "mean_valid_observations_per_pixel": round(float(sums.mean()), 2),
                "min": int(sums.min()), "max": int(sums.max()),
                "histogram": {str(int(k)): int(v)
                              for k, v in zip(*np.unique(sums, return_counts=True))},
                "mask": "primary (reject SCL 0,1,3,8,9,10)",
            }

    # ---- seasonal comparison 2020 vs 2024
    seasonal = {}
    for year in (2020, 2024):
        y = mdf[mdf["year"] == year]
        if len(y):
            seasonal[str(year)] = {
                "days_all4_clear_total": int(y["days_all4_clear"].sum()),
                "days_any_clear_total": int(y["days_any_clear"].sum()),
                "by_month_all4_clear": {str(int(r.month)): int(r.days_all4_clear)
                                        for r in y.itertuples()},
                "by_month_any_clear": {str(int(r.month)): int(r.days_any_clear)
                                       for r in y.itertuples()},
                "best_month_all4": (int(y.loc[y["days_all4_clear"].idxmax(), "month"])
                                    if y["days_all4_clear"].max() > 0 else None),
            }

    sdf = pd.DataFrame(seam_rows)

    # per-tile clear-day counts for the tiles our points actually fall in
    cat2 = cat.copy()
    cat2["clear"] = cat2["cloud_cover"] <= CLEAR_CLOUD_PCT
    tile_clear = {}
    for tile in sorted(set(point_tiles.values())):
        sub = cat2[cat2["tile"] == tile]
        tile_clear[tile] = {str(int(y)): int(g["clear"].sum())
                            for y, g in sub.groupby("year")}
        tile_clear[tile]["days_observed"] = int(len(sub["date"].unique()))

    summary = {
        "run_date": RUN_DATE,
        "stac": STAC_URL,
        "collection": COLLECTION,
        "envelope": env_path.name,
        "bbox": bbox,
        "mask_classes_rejected": sorted(MASK_CLASSES),
        "clear_cloud_threshold_pct": CLEAR_CLOUD_PCT,
        "window_m": WINDOW_M,
        "max_dates_per_year": MAX_DATES_PER_YEAR,
        "catalogue_rows": int(len(cat)),
        "point_tiles": point_tiles,
        "per_tile_clear_days": tile_clear,
        "per_point": per_point,
        "worked_example_per_pixel_counts": worked_example,
        "seasonal_2020_vs_2024": seasonal,
        "seam_check": {
            "tiles_expected": TILES,
            "per_year_days_all_four": {str(y): int(g["all_four"].sum())
                                       for y, g in sdf.groupby("year")},
            "per_year_days_observed": {str(y): int(len(g)) for y, g in sdf.groupby("year")},
        },
        "reads_performed": int(len(df)),
    }
    out_json = PILOT_DIR / f"s2_pilot_summary_{RUN_DATE}.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    log(f"Wrote {out_json.relative_to(PROJECT)}")

    log("\n=== PILOT SUMMARY ===")
    log(json.dumps({k: summary[k] for k in
                    ["point_tiles", "seasonal_2020_vs_2024", "seam_check",
                     "worked_example_per_pixel_counts"]}, indent=2))
    log("\nPer-point valid fractions:")
    log(json.dumps(per_point, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
