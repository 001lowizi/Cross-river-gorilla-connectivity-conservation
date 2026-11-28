"""Stage 3, Task B: Sentinel-2 L2A reflectance-compositing experiment.

Run from the workspace root:

    .\\.venv\\Scripts\\python.exe "flood cross river/habitat conservation/cross-river-gorilla-forest-connectivity/notebooks/03_reflectance_compositing_pilot.py"

Purpose: limited real-BOA-reflectance QC, not classification (Task B).

Seven purposive 5.12 km windows cover Afi Mountain, Afi River, Mbe,
Okwangwo, two intervening areas and the actual west-first mosaic switch
line at the T32NMM raster east edge. Metrics use only pixels inside the
adopted analytical envelope; this is NOT a probability sample of that area.

Compare genuine contiguous Nov 2020-Feb 2021 and Nov 2023-Feb 2024 seasons
with their Dec-Feb subsets. Separate Jan-Feb 2020/2024 endpoint checks keep
all support data within 2020-2024. At most four chronologically evenly spaced
dates per month are selected; cloud percentage does not select or mask dates.
Counts describe the sampled dates, not every observation in the archive.

Decode each item using its actual product-metadata quantification and BOA
band offsets. Do not apply the sun-distance conversion factor a second time.
PC processing baselines are recorded separately from the CDSE catalogue.

SCL and SWIR are replicated from aligned 20 m pixels onto the fixed 10 m
grid (nearest; no new spatial detail). The SCL mask AND reflectance nodata
are applied before mosaicking and median compositing. Strict-SCL and 60 m
cloud/shadow-buffer sensitivities restrict the same selected observations.
Overlapping tiles count once per date and use one coherent spectral vector.

Small crop caches permit restarts and are ignored by Git. No whole scenes,
five-year classification, accuracy estimate or ecological-change result.
Use --retry-failed for one bounded retry of previously failed selections.
Valid v4 crops are preserved; recovery and northern-footprint caches are separate.

Outputs
-------
outputs/compositing/compositing_date_stats_<date>.csv     per AOI x date clear fractions
outputs/compositing/compositing_summary_<date>.json       headline measured numbers
outputs/compositing/compositing_data_sources_<date>.csv   item ids, baselines, cloud, dates
outputs/compositing/compositing_run_config_<date>.json    settings + software versions
outputs/compositing/composite_crops_<date>.npz            small preview stacks for task D
outputs/figures/fig1_study_area_overview.png              (also PDF)
outputs/figures/fig2_example_reflectance_composite.png
outputs/figures/fig3_seasonal_composite_comparison.png
outputs/figures/fig4_valid_observation_coverage.png
outputs/figures/fig6_scene_cloud_vs_clear_fraction.png
outputs/figures/fig7_valid_fraction_timeseries.png
outputs/figures/fig8_tile_seam_check.png        (cross-tile consistency in the overlap)

Figure 5 (reference-data comparison) is produced by 04_reference_data_check.py.
No accuracy figure, no gorilla-presence claim, no classification is made here.
"""

from __future__ import annotations

import datetime as dt
import argparse
import hashlib
import json
import platform
import re
import shutil
import sys
import time
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", message="All-NaN slice encountered")
warnings.filterwarnings("ignore", message="Mean of empty slice")
import numpy as np
import pandas as pd
import rasterio
import requests
import yaml
from matplotlib.patches import Patch, Rectangle
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from pyproj import Transformer
from rasterio.windows import Window, from_bounds
from rasterio.transform import from_origin
from rasterio.features import rasterize
from requests.adapters import HTTPAdapter
from shapely.geometry import box, mapping
from shapely.ops import unary_union
from urllib3.util.retry import Retry

# ---------------------------------------------------------------- paths
PROJECT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT / "config" / "project_config.yaml"
BOUNDARY_DIR = PROJECT / "data" / "external" / "boundaries"
OUT_DIR = PROJECT / "outputs" / "compositing"
FIG_DIR = PROJECT / "outputs" / "figures"
RUN_DATE = dt.date.today().isoformat().replace("-", "")
sys.path.insert(0, str(PROJECT / "src"))
from cross_river_gorilla.preprocessing import (
    decode_reflectance, masked_median, nearest_upsample, parse_radiometry,
    qa_masks, select_clear_tiles,
)
from cross_river_gorilla.visualization import (
    figure_caption, map_frame, reflectance_rgb, save_qc_figure,
)
from cross_river_gorilla.pilot_completion import (
    ContainerSigner, RecoveryTileReads, base_crop_cache_id, complete_same_date_records,
    read_product_metadata, supplement_cache_directory, temporal_support,
)

STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
SIGN_URL = "https://planetarycomputer.microsoft.com/api/sas/v1/sign"
COLLECTION = "sentinel-2-l2a"
TILES = ["T32NMM", "T32NNM"]          # the two MGRS tiles our AOIs fall in
EXTRA_TILES: list[str] = []
ANALYSIS_CRS = "EPSG:32632"
TEMP_CATALOGUE = Path(
    r"C:\Users\lowizi\AppData\Local\Temp\opencode\habitat_research\s2_l2a_catalogue_2020_2024.csv"
)
_TILE_RE = re.compile(r"(T32N?[A-Z]{2,3})")
PERIODS: dict = {}


def log(msg: str) -> None:
    print(msg, flush=True)


# ---------------------------------------------------------------- config
def load_settings() -> dict:
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    s = cfg["stage3_readiness"]
    log(f"Config: {CONFIG_PATH.relative_to(PROJECT)} (stage3_readiness)")
    return s


# ---------------------------------------------------------------- catalogue
def load_catalogue(path: Path) -> pd.DataFrame:
    """Preserve the existing small metadata audit for a portable re-run."""
    if not path.exists() and TEMP_CATALOGUE.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TEMP_CATALOGUE, path)
    if not path.exists():
        raise FileNotFoundError(f"Existing Sentinel-2 catalogue audit missing: {path}")
    raw = pd.read_csv(path)
    log(f"Catalogue: reused {len(raw)} rows / {raw['date'].nunique()} dates")
    return pd.DataFrame({"date": pd.to_datetime(raw["date"]).dt.strftime("%Y-%m-%d"),
                         "tile": raw["tile"], "cloud_cover": raw["cloud_cover_pct"],
                         "name": raw["name"], "year": raw["year"]})


def sample_dates(cat: pd.DataFrame, periods: dict, maximum: int) -> list[str]:
    """Evenly spaced within each calendar month; never rank by scene cloud."""
    available = sorted(set(cat["date"]))
    picked = set()
    for spec in periods.values():
        months = {}
        for date in available:
            if spec["start"] <= date <= spec["end"]:
                months.setdefault(date[:7], []).append(date)
        for dates in months.values():
            indices = np.linspace(0, len(dates) - 1, min(maximum, len(dates))).round().astype(int)
            picked.update(dates[i] for i in indices)
    return sorted(picked)


# ---------------------------------------------------------------- PC access
_sign_fail_until = 0.0
_item_cache: dict[tuple[str, str], dict | None] = {}
BBOX: list[float] = []
_stac_session = requests.Session()
_stac_session.mount("https://", HTTPAdapter(max_retries=Retry(
    total=2, backoff_factor=1, allowed_methods={"GET"}, status_forcelist=(429, 502, 503, 504),
)))


def authorize_asset(href: str, fresh: bool = False) -> str:
    """Request service-issued read permissions with bounded HTTP 429 backoff.

    Expiry-aware container reuse is handled by ContainerSigner, not an
    unbounded per-href cache. Credentials are never written to outputs.
    """
    global _sign_fail_until
    delay = 1.0
    for _ in range(6):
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
            return signed
        except requests.HTTPError:
            time.sleep(delay)
            delay *= 2
    raise RuntimeError(f"could not sign after retries: {href[:120]}")


_container_signer = ContainerSigner(authorize_asset)


def sign(href: str, fresh: bool = False) -> str:
    """Compatible callback for base and supplemental window reads."""
    return _container_signer(href, fresh=fresh)


def pc_item_for(date: str, tile: str) -> dict | None:
    """Resolve the PC STAC item for (date, tile). bbox filter required:
    an unbounded date search returns the first 100 items worldwide."""
    key = (date, tile)
    if key in _item_cache:
        return _item_cache[key]
    r = _stac_session.get(
        f"{STAC_URL}/search",
        params={"collections": COLLECTION, "bbox": ",".join(map(str, BBOX or [8.8, 6.0, 9.4, 6.5])),
                "datetime": f"{date}T00:00:00Z/{date}T23:59:59Z", "limit": 100},
        timeout=(12, 45),
    )
    r.raise_for_status()
    features = r.json().get("features", [])
    for wanted in dict.fromkeys(TILES + EXTRA_TILES + [tile]):
        matches = [f for f in features if wanted in f["id"]]
        matches.sort(key=lambda f: (baseline_tuple(f["properties"].get("s2:processing_baseline", "0")),
                                    f["id"]), reverse=True)
        _item_cache[(date, wanted)] = matches[0] if matches else None
    return _item_cache.get(key)


# ---------------------------------------------------------------- reflectance
def _int_window(transform, bounds) -> Window:
    """bounds = (left, bottom, right, top) already snapped to the 20 m grid, so
    offsets are integral on both the 10 m and 20 m S2 grids."""
    w = from_bounds(*bounds, transform)
    values = (w.col_off, w.row_off, w.width, w.height)
    if not all(np.isclose(v, round(v), atol=1e-6, rtol=0) for v in values):
        raise ValueError("Crop does not align to the native pixel grid")
    return Window(*(int(round(v)) for v in values))


def baseline_tuple(baseline: str) -> tuple[int, ...]:
    nums = [int(x) for x in re.findall(r"\d+", str(baseline))]
    return tuple(nums) if nums else (0,)


def read_crop(src, bounds) -> np.ndarray:
    """Clip at raster edges and pad locally; never build a remote boundless VRT."""
    win = _int_window(src.transform, bounds)
    out = np.zeros((int(win.height), int(win.width)), dtype=src.dtypes[0])
    c0, r0 = max(0, int(win.col_off)), max(0, int(win.row_off))
    c1 = min(src.width, int(win.col_off + win.width))
    r1 = min(src.height, int(win.row_off + win.height))
    if c1 > c0 and r1 > r0:
        arr = src.read(1, window=Window(c0, r0, c1 - c0, r1 - r0))
        rr, cc = r0 - int(win.row_off), c0 - int(win.col_off)
        out[rr:rr + arr.shape[0], cc:cc + arr.shape[1]] = arr
    return out


def tile_bounds(item: dict):
    signed = sign(item["assets"]["SCL"]["href"])
    with rasterio.open(signed) as src:
        if str(src.crs) != ANALYSIS_CRS:
            log(f"  !! unexpected tile CRS {src.crs} (expected {ANALYSIS_CRS})")
        b = src.bounds
    return b.left, b.bottom, b.right, b.top  # EPSG:32632


# ---------------------------------------------------------------- AOI windows
def aoi_bounds(lon: float, lat: float, size_m: float, tf) -> tuple[float, ...]:
    """UTM bounds, centre snapped to the 20 m grid so all dates and all
    resolutions share one exact pixel grid."""
    x, y = tf.transform(lon, lat)
    cx, cy = round(x / 20.0) * 20.0, round(y / 20.0) * 20.0
    h = size_m / 2.0
    return (cx - h, cy - h, cx + h, cy + h)


# ---------------------------------------------------------------- statistics
def composite_stack(data: dict, aoi: str, period: str, months,
                    mask_name: str = "primary") -> dict | None:
    """Median of explicitly masked records within a real contiguous period."""
    spec = PERIODS[period]
    dates = sorted(d for d in data[aoi]
                   if spec["start"] <= d <= spec["end"] and int(d[5:7]) in months)
    if not dates:
        return None
    result = masked_median([data[aoi][d] for d in dates], mask_name)
    result["dates"] = dates
    result["inside"] = data[aoi][dates[0]].get("inside", np.ones(result["n_obs"].shape, dtype=bool))
    return result


def obs_stats(n_obs: np.ndarray, inside: np.ndarray | None = None) -> dict:
    n_obs = n_obs[inside] if inside is not None else n_obs.ravel()
    total = int(n_obs.size)
    if not total:
        return {"pixels": 0}
    return {
        "pixels": total,
        "mean": round(float(n_obs.mean()), 2),
        "median": float(np.median(n_obs)),
        "p10": float(np.percentile(n_obs, 10)),
        "p90": float(np.percentile(n_obs, 90)),
        "min": int(n_obs.min()),
        "max": int(n_obs.max()),
        "pct_ge1": round(100.0 * float((n_obs >= 1).sum()) / total, 2),
        "pct_ge3": round(100.0 * float((n_obs >= 3).sum()) / total, 2),
        "pct_ge5": round(100.0 * float((n_obs >= 5).sum()) / total, 2),
        "pct_zero": round(100.0 * float((n_obs == 0).sum()) / total, 2),
    }


# ---------------------------------------------------------------- figures
SITE_COLORS = {"Afi Mountain": "#1b7837", "Afi River": "#7fbf7b",
               "Mbe": "#e08214", "Okwangwo": "#2166ac"}
AOI_COLORS = ["#1b7837", "#7fbf7b", "#e08214", "#2166ac", "#762a83", "#c51b7d", "#000000"]
AOI_LABELS = {"afi_complex": "Afi Mountain", "afi_river": "Afi River",
              "mbe": "Mbe Mountains", "okwangwo": "Okwangwo",
              "matrix_east": "Eastern intervening window",
              "matrix_west": "Western intervening window", "tile_seam": "Raster-edge window"}
PERIOD_LABELS = {"early_dry_season": "2020/21", "late_dry_season": "2023/24",
                 "endpoint_2020": "Jan-Feb 2020", "endpoint_2024": "Jan-Feb 2024"}


def preview_rgb(comp: dict, recipe=("B04", "B03", "B02")) -> np.ndarray:
    """Fixed stretch; missing observations and excluded pixels are explicit."""
    rgb = reflectance_rgb(*(comp["bands"][b] for b in recipe))
    rgb[comp["n_obs"] == 0] = (0.04, 0.04, 0.04)
    rgb[~comp["inside"]] = (0.87, 0.87, 0.87)
    return rgb


def preview_legend(fig) -> None:
    handles = [Patch(fc="0.04", label="No usable observation"),
               Patch(fc="0.87", label="Outside analytical envelope")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.115),
               ncol=2, fontsize=8, frameon=False)


def decorate_map(ax, bounds, bar_m: int = 2000, pad: float = 0.04) -> None:
    map_frame(ax, bounds, bar_m)


def save_fig(fig, name: str, bottom: float = 0.18) -> None:
    folder = FIG_DIR / f"stage3_{RUN_DATE}"
    save_qc_figure(fig, folder, name, bottom=bottom)
    log(f"Figure -> {folder.relative_to(PROJECT).as_posix()}/{name}.png")


def footnote(fig, text: str, y: float = 0.015) -> None:
    figure_caption(fig, text)


# ---------------------------------------------------------------- Figure 1
def fig1_overview(aoi_rects: dict, aoi_tiles: dict) -> None:
    """Study-area overview: envelope, four conservation areas, test windows."""
    env_files = sorted(BOUNDARY_DIR.glob("analytical_envelope_concave_*.geojson"))
    work_files = sorted(BOUNDARY_DIR.glob("working_set_four_localities_*.geojson"))
    ng_files = sorted(BOUNDARY_DIR.glob("nigeria_adm0_gbopen_*.geojson"))
    if not (env_files and work_files and ng_files):
        log("Figure 1 skipped: boundary files missing -> run 01_build_working_boundaries.py first")
        return
    import geopandas as gpd

    env = gpd.read_file(env_files[-1]).to_crs(ANALYSIS_CRS)
    work = gpd.read_file(work_files[-1]).to_crs(ANALYSIS_CRS)
    ng = gpd.read_file(ng_files[-1]).to_crs(ANALYSIS_CRS)
    names = {354003: "Afi Mountain", 36919: "Afi River", 354002: "Mbe",
             20299: "Okwangwo"}

    fig = plt.figure(figsize=(12, 9))
    ax = fig.add_axes([0.06, 0.16, 0.60, 0.76])
    ng.boundary.plot(ax=ax, color="0.4", linewidth=1.0, zorder=0)
    env.boundary.plot(ax=ax, color="#b2182b", linewidth=2.0, zorder=2)
    for _, row in work.iterrows():
        sid = int(row["site_id"])
        nm = names.get(sid, str(row["name"]))
        gpd.GeoSeries([row.geometry], crs=ANALYSIS_CRS).plot(
            ax=ax, color=SITE_COLORS.get(nm, "0.5"), edgecolor="black",
            linewidth=0.8, alpha=0.75, zorder=3)
        c = row.geometry.representative_point()
        ax.annotate(nm, (c.x, c.y), fontsize=8.5, fontweight="bold", ha="center",
                    va="bottom", xytext=(0, 6), textcoords="offset points", zorder=6,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.5", alpha=0.85))
    for i, (aoi, (left, bottom, right, top)) in enumerate(aoi_rects.items(), 1):
        ax.add_patch(Rectangle((left, bottom), right - left, top - bottom,
                                fill=False, edgecolor="#08519c", linewidth=1.3,
                                linestyle="--", zorder=5))
        ax.text(left, bottom, f"A{i}", color="#08519c", fontsize=7.5, zorder=7,
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
    handles = [Patch(fc=SITE_COLORS["Afi Mountain"], ec="black", label="Afi Mountain WS"),
               Patch(fc=SITE_COLORS["Afi River"], ec="black", label="Afi River FR"),
               Patch(fc=SITE_COLORS["Mbe"], ec="black", label="Mbe Mountains"),
               Patch(fc=SITE_COLORS["Okwangwo"], ec="black", label="Okwangwo Div. CRNP (N part)"),
               Patch(fc="none", ec="#b2182b", lw=2, label="Analytical envelope (concave)"),
               Patch(fc="none", ec="#08519c", lw=1.3, ls="--",
                     label="Reflectance test windows (this stage)"),
               Patch(fc="none", ec="0.4", lw=1.0, label="Nigeria outline (ADM0)")]
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(0.69, 0.56),
                fontsize=8.5, frameon=True, framealpha=0.95, borderpad=0.8)
    fig.text(0.71, 0.23, "Purposive windows (5.12 km wide):\n" + "\n".join(
        f"A{i}  {AOI_LABELS[a]}" for i, a in enumerate(aoi_rects, 1)), fontsize=8, va="bottom")

    minx, miny, maxx, maxy = env.total_bounds
    dx, dy = (maxx - minx) * 0.12, (maxy - miny) * 0.12
    ax.set_xlim(minx - dx, maxx + dx)
    ax.set_ylim(miny - dy, maxy + dy)

    ax_in = fig.add_axes([0.71, 0.73, 0.17, 0.19])
    ng.boundary.plot(ax=ax_in, color="0.3", linewidth=0.6)
    env.boundary.plot(ax=ax_in, color="#b2182b", linewidth=1.4)
    ax_in.set_xlim(ng.total_bounds[0] - 0.5, ng.total_bounds[2] + 0.5)
    ax_in.set_ylim(ng.total_bounds[1] - 0.5, ng.total_bounds[3] + 0.5)
    ax_in.set_xticks([]); ax_in.set_yticks([])
    for s in ax_in.spines.values():
        s.set_edgecolor("0.4")
    ax_in.set_title("Nigeria (locator)", fontsize=7.5, pad=2)

    decorate_map(ax, (minx, miny, maxx, maxy), bar_m=20_000, pad=0.0)
    ax.set_xlim(minx - dx, maxx + dx)
    ax.set_ylim(miny - dy, maxy + dy)
    ax.set_title("Study area and reflectance-compositing test windows\n"
                 "Nigerian Cross River gorilla landscape, 2020-2024", fontsize=12)
    footnote(fig,
             "Sources: WDPCA/Protected Planet provisional polygons (retrieved 25 Nov 2026, non-commercial "
             "licence, attribution required); analytical envelope D2 (concave hull, clipped to Nigeria); "
             "Nigeria outline geoBoundaries gbOpen ADM0 (CC BY 4.0); test windows defined in "
             "config/project_config.yaml (stage3_readiness.aois). CRS EPSG:32632.\n"
             "The envelope is an analytical extent only - not an official corridor, and this figure implies "
             "no gorilla presence, movement or occupancy.", y=0.02)
    save_fig(fig, "fig1_study_area_overview")


# ---------------------------------------------------------------- Figures 2-4
def fig2_example_composite(comp: dict, aoi: str, season: str, window_name: str,
                           bounds, n_dates: int) -> None:
    b = comp["bands"]
    true_c = preview_rgb(comp)
    false_c = preview_rgb(comp, ("B08", "B04", "B03"))
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.2))
    for ax, img, ttl in ((axes[0], true_c, "True colour (B4, B3, B2)"),
                         (axes[1], false_c, "False colour (B8, B4, B3)")):
        ax.imshow(img, extent=[bounds[0], bounds[2], bounds[1], bounds[3]],
                  interpolation="nearest")
        ax.set_title(ttl, fontsize=10)
        decorate_map(ax, bounds, bar_m=2000)
    fig.suptitle(f"Sentinel-2 L2A reflectance preview - {AOI_LABELS[aoi]}, "
                  f"{season} {window_name} ({n_dates} sampled dates)", fontsize=12)
    preview_legend(fig)
    footnote(fig,
             "Source: Sentinel-2 L2A surface reflectance, Planetary Computer STAC (SAS-signed window "
             f"reads), dates {comp['dates'][0]} to {comp['dates'][-1]}. Mask: SCL rejects 0,1,3,8,9,10 "
              "plus all-band nodata (20 m SCL nearest-replicated to 10 m). Identical fixed RGB stretch "
              "0-0.30 reflectance, gamma 1.8; colours are reflectance, not land-cover classes. "
              "CRS EPSG:32632. Composite produced by "
             "notebooks/03_reflectance_compositing_pilot.py - preview only, not a classification.")
    save_fig(fig, "fig2_example_reflectance_composite")


def fig3_seasonal_comparison(data: dict, aoi: str, windows: dict, periods: list,
                             bounds) -> None:
    fig, axes = plt.subplots(len(periods), len(windows), figsize=(11, 10),
                             squeeze=False)
    for r, period in enumerate(periods):
        for c, (wname, months) in enumerate(windows.items()):
            ax = axes[r][c]
            comp = composite_stack(data, aoi, period, months)
            if comp is None:
                ax.set_title(f"{PERIOD_LABELS[period]} {wname}: no readable dates", fontsize=10)
                continue
            img = preview_rgb(comp)
            ax.imshow(img, extent=[bounds[0], bounds[2], bounds[1], bounds[3]],
                      interpolation="nearest")
            mean_obs = float(comp["n_obs"][comp["inside"]].mean())
            label = "Nov-Feb" if wname == "nov_feb" else "Dec-Feb"
            ax.set_title(f"{PERIOD_LABELS[period]} {label}: {len(comp['dates'])} sampled dates, "
                         f"mean {mean_obs:.1f} obs/pixel", fontsize=9.5)
            decorate_map(ax, bounds, bar_m=2000)
    fig.suptitle(f"Seasonal composite QC - {AOI_LABELS[aoi]}\n"
                  "Contiguous 2020/21 and 2023/24 dry seasons (not calendar-year maps)", fontsize=12)
    preview_legend(fig)
    footnote(fig,
             "Source: Sentinel-2 L2A surface reflectance via Planetary Computer. Windows are "
              "Nov 2020-Feb 2021 and Nov 2023-Feb 2024; Dec-Feb is a nested subset. At most four "
              "evenly spaced catalogue dates per month; no scene-cloud filter. SCL-primary plus "
              "all-band nodata before the median. RGB fixed 0-0.30 reflectance, gamma 1.8. "
              "Statistics use only pixels inside the envelope. More inputs do not prove cleaner "
              "reflectance or accuracy. CRS EPSG:32632.")
    save_fig(fig, "fig3_seasonal_composite_comparison")


def fig4_coverage(n_obs_by_aoi: dict, bounds_by_aoi: dict, season: str,
                  window_name: str, inside_by_aoi: dict) -> None:
    aois = list(n_obs_by_aoi)
    fig, axes = plt.subplots(1, len(aois), figsize=(6.2 * len(aois), 6.0),
                             squeeze=False)
    vmax = max(int(a.max()) for a in n_obs_by_aoi.values())
    for i, aoi in enumerate(aois):
        ax = axes[0][i]
        n = n_obs_by_aoi[aoi]
        b = bounds_by_aoi[aoi]
        cmap = plt.get_cmap("viridis").copy()
        cmap.set_bad("0.87")
        im = ax.imshow(np.ma.array(n, mask=~inside_by_aoi[aoi]),
                       extent=[b[0], b[2], b[1], b[3]], cmap=cmap,
                       vmin=0, vmax=vmax, interpolation="nearest")
        st = obs_stats(n, inside_by_aoi[aoi])
        ax.set_title(f"{AOI_LABELS[aoi]}\nmean {st['mean']}, min {st['min']}, "
                     f"{st['pct_ge3']:.1f}% with >=3 obs", fontsize=10)
        decorate_map(ax, b, bar_m=2000)
        cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03,
                         label="Usable sampled dates per pixel")
        cb.locator = MaxNLocator(integer=True)
        cb.update_ticks()
    fig.legend(handles=[Patch(fc="0.87", label="Outside analytical envelope")],
               loc="lower center", bbox_to_anchor=(0.5, 0.12), fontsize=8, frameon=False)
    fig.suptitle(f"Valid-observation coverage - {season} {window_name} "
                  "sampled median-composite inputs", fontsize=12)
    footnote(fig,
             "Source: Sentinel-2 L2A via Planetary Computer; counted per pixel after the SCL mask "
              "and all-band nodata (reject 0,1,3,8,9,10, 20 m SCL nearest-replicated to 10 m) "
              "over the selected dates, not the full archive. Overlapping tiles count once per date. "
             "Zero-observation pixels (dark/viridis floor) are composite holes. Coverage of these test "
              "windows is not coverage of the whole study area; >=3 is a proposed QC screen, "
              "not demonstrated map accuracy. CRS EPSG:32632.")
    save_fig(fig, "fig4_valid_observation_coverage")


# ---------------------------------------------------------------- Figures 6-8
def fig6_scene_vs_clear(stats: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    for i, (aoi, g) in enumerate(stats.groupby("aoi")):
        ax.scatter(g["scene_cloud_pct"], 100.0 * g["clear_primary"],
                   s=26, alpha=0.75, color=AOI_COLORS[i % len(AOI_COLORS)],
                   label=aoi, edgecolor="white", linewidth=0.4)
    lim = 100.0
    ax.plot([0, 100], [100, 0], "k--", lw=1, label="100 - scene cloud % (not a pixel mask)")
    r = float(stats["scene_cloud_pct"].corr(stats["clear_primary"]))
    over = int(((stats["scene_cloud_pct"] >= 20) & (stats["clear_primary"] >= 0.8)).sum())
    under = int(((stats["scene_cloud_pct"] <= 20) & (stats["clear_primary"] < 0.5)).sum())
    ax.set_xlabel("PC scene cloud % (maximum of readable tiles for the window)")
    ax.set_ylabel("Usable reflectance pixels inside envelope % (SCL + all-band nodata)")
    ax.set_title("Scene cloud percentage is not clear-pixel percentage\n"
                  f"n = {len(stats)} purposive AOI-date pairs; descriptive r = {r:.2f}", fontsize=11)
    ax.text(0.03, 0.96, f"scene >=20% but window clear >=80%: {over}\n"
                        f"scene <=20% but window clear <50%: {under}",
            transform=ax.transAxes, va="top", fontsize=9,
            bbox=dict(boxstyle="round", fc="white", ec="0.6"))
    ax.legend(fontsize=8, loc="lower right")
    ax.set_xlim(-2, lim)
    ax.set_ylim(-2, 102)
    footnote(fig,
              "Source: Sentinel-2 L2A via Planetary Computer. x is PC eo:cloud_cover, not the CDSE "
              "reprocessing metadata; y is primary-SCL and finite-six-band acceptance. The dashed "
              "line is the hypothetical tile-clear percentage, not y=x. Sampled dry-season dates "
              "in 2020, 2021, 2023 and 2024; repeated locations/dates are not independent samples. "
              "This diagnostic is not landscape inference or a cloud-detection accuracy test.")
    save_fig(fig, "fig6_scene_cloud_vs_clear_fraction")


def fig7_valid_fraction_timeseries(stats: pd.DataFrame, dates: list[str]) -> None:
    table = stats.pivot(index="aoi", columns="date", values="clear_primary").reindex(
        index=[a for a in AOI_LABELS if a in set(stats["aoi"])], columns=dates)
    fig, ax = plt.subplots(figsize=(13, 6.5))
    cmap = plt.get_cmap("viridis").copy()
    cmap.set_bad("0.87")
    im = ax.imshow(np.ma.masked_invalid(table.to_numpy() * 100), cmap=cmap,
                   vmin=0, vmax=100, aspect="auto", interpolation="nearest")
    ax.set_yticks(range(len(table)))
    ax.set_yticklabels([AOI_LABELS[a] for a in table.index], fontsize=8)
    ax.set_xticks(range(len(dates)))
    ax.set_xticklabels(dates, rotation=90, fontsize=7)
    ax.set_xlabel("Selected acquisition dates (equal column width, not a continuous time axis)")
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02, label="Usable pixels inside envelope (%)")
    ax.legend(handles=[Patch(fc="0.87", label="No readable observation")],
              loc="upper left", bbox_to_anchor=(0, 1.1), fontsize=8, frameon=False)
    fig.suptitle("Per-date usable-pixel fraction in seven purposive test windows\n"
                  "Real reflectance + SCL acceptance, not scene-cloud metadata", fontsize=12)
    footnote(fig,
              "Source: Sentinel-2 L2A via Planetary Computer, acquisition records in outputs/compositing. "
              "Each cell is the fraction of in-envelope pixels with primary-SCL acceptance and valid "
              "reflectance in all six bands on that date. At most four evenly spaced dates per month; "
              "no scene-cloud filtering. These seven 5.12 km windows are not a probability sample. "
              "Display and statistics are diagnostics, not classification accuracy.")
    save_fig(fig, "fig7_valid_fraction_timeseries", bottom=0.38)


def fig8_seam_check(comp: dict, bounds, seam_x: float, agg: dict) -> None:
    b = comp["bands"]
    img = preview_rgb(comp)
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.0))
    ax = axes[0]
    ax.imshow(img, extent=[bounds[0], bounds[2], bounds[1], bounds[3]],
              interpolation="nearest")
    ax.axvline(seam_x, color="red", linestyle="--", lw=1.6)
    ax.set_title("2023/24 Nov-Feb preview across the\n"
                  "T32NMM raster east edge (true colour)", fontsize=10)
    decorate_map(ax, bounds, bar_m=2000)
    ax.legend(handles=[Line2D([0], [0], color="red", ls="--", label="NMM east edge: 509,760 m E"),
                       Patch(fc="0.87", label="Outside envelope")], loc="upper left", fontsize=7)

    ax = axes[1]
    labels = list(agg)
    xs = np.arange(len(labels))
    med = [agg[k]["median_abs_diff_x1000"] for k in labels]
    p95 = [agg[k]["p95_abs_diff_x1000"] for k in labels]
    ax.bar(xs - 0.2, med, width=0.4, label="median |NMM - NNM|",
           color="#4575b4")
    ax.bar(xs + 0.2, p95, width=0.4, label="95th percentile |NMM - NNM|",
           color="#fdae61")
    for i, k in enumerate(labels):
        ax.text(i, max(med[i], p95[i]) * 1.05,
                f"{agg[k]['median_rel_pct']:.2f}%", ha="center", fontsize=8.5)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels)
    ax.set_ylabel("reflectance difference x 1000")
    ax.set_title("Paired, primary-SCL-clear overlap pixels\n"
                 f"(median across {agg[labels[0]]['n_dates']} dates, "
                 f"~{agg[labels[0]]['overlap_px_per_date']} px/date)", fontsize=10)
    ax.legend(fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)
    footnote(fig,
             "Source: Sentinel-2 L2A via Planetary Computer (03_reflectance_compositing_pilot.py). "
              "Tile raster overlap is 9,780 m (NNM west edge 499,980 m E). Only the western half of "
              "this window is in both rasters; the red line is the actual NMM coverage edge, not a "
              "nominal MGRS boundary. West-first among clear tiles; cloud fallback can also switch "
              "source within the overlap. Bars aggregate same-date/same-pixel differences over all "
              "selected periods (median of per-date median/P95); annotations are median relative "
              "differences. This diagnostic neither bounds all seam artefacts nor estimates "
              "accuracy. RGB fixed 0-0.30 reflectance, gamma 1.8. CRS EPSG:32632.")
    save_fig(fig, "fig8_tile_seam_check")


# ---------------------------------------------------------------- main
def main(retry_failed: bool = False, dates_per_month: int | None = None) -> int:
    t0 = time.time()
    settings = load_settings()
    if dates_per_month is not None:
        if not 1 <= dates_per_month <= settings["date_sampling"]["max_dates_per_month"]:
            raise ValueError("The repeat must stay within the configured monthly sampling cap")
        settings["date_sampling"]["max_dates_per_month"] = dates_per_month
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    global STAC_URL, SIGN_URL, COLLECTION, TILES, EXTRA_TILES, ANALYSIS_CRS
    STAC_URL, SIGN_URL = settings["stac_url"], settings["sign_url"]
    COLLECTION, TILES = settings["collection"], settings["tiles"]
    EXTRA_TILES = list(dict.fromkeys(t for tiles in settings["footprint_completion"]["aoi_extra_tiles"].values()
                                    for t in tiles))
    ANALYSIS_CRS = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))["crs"]["analysis"]
    PERIODS.clear()
    PERIODS.update(settings["periods"])
    res = int(settings["grid_resolution_m"])
    reject_primary = list(settings["masking"]["scl_reject_primary"])
    strict_keep = settings["masking"]["strict_keep"]
    buffer_m = settings["masking"]["cloud_shadow_buffer_m"]
    # A read halo makes the dilation correct at the test-window edges.
    halo_m = int(np.ceil(buffer_m / (2 * res)) * 2 * res)
    halo_px = halo_m // res
    trim = (slice(halo_px, -halo_px), slice(halo_px, -halo_px)) if halo_px else (slice(None), slice(None))
    windows: dict[str, list[int]] = settings["seasonal_windows"]
    bands10 = list(settings["bands"]["reflectance_10m"])
    bands20 = list(settings["bands"]["reflectance_20m"])
    bands = bands10 + bands20
    assets = ["SCL"] + bands

    env_files = sorted(BOUNDARY_DIR.glob("analytical_envelope_concave_*.geojson"))
    pts_files = sorted(BOUNDARY_DIR.glob("pilot_sample_points_*.geojson"))
    if not env_files or not pts_files:
        log("ERROR: envelope/points geojson missing -> run 01_build_working_boundaries.py first")
        return 1
    import geopandas as gpd
    env = gpd.read_file(env_files[-1]).to_crs("EPSG:4326")
    pts = gpd.read_file(pts_files[-1]).to_crs("EPSG:4326")
    env_utm = env.to_crs(ANALYSIS_CRS).geometry.iloc[0]
    BBOX[:] = [round(float(v), 5) for v in env.total_bounds]
    coords = {r["point_id"]: (r.geometry.x, r.geometry.y) for _, r in pts.iterrows()}
    tf = Transformer.from_crs("EPSG:4326", ANALYSIS_CRS, always_xy=True)

    catalogue_path = PROJECT / settings["catalogue_path"]
    try:
        cat = load_catalogue(catalogue_path)
    except FileNotFoundError as exc:
        log(f"ERROR: {exc}")
        return 1
    catalogue_sha = hashlib.sha256(catalogue_path.read_bytes()).hexdigest()
    prior_cfg = OUT_DIR / f"compositing_run_config_{RUN_DATE}.json"
    if prior_cfg.exists():
        previous = json.loads(prior_cfg.read_text(encoding="utf-8"))
        if previous.get("settings") != settings or previous.get("catalogue_sha256") != catalogue_sha:
            raise ValueError("This output date already has a different catalogue or sampling plan")
    all_dates = sample_dates(cat, PERIODS, settings["date_sampling"]["max_dates_per_month"])
    cloud_lookup = {(r["date"], r["tile"]): float(r["cloud_cover"])
                    for _, r in cat.iterrows()}
    log(f"Selected {len(all_dates)} unique dates, evenly spaced within months; no scene-cloud filter")
    probe_date = next(d for d in all_dates if d.startswith("2024"))
    items_probe = {t: pc_item_for(probe_date, t) for t in TILES}
    if any(v is None for v in items_probe.values()):
        raise RuntimeError(f"Probe date {probe_date} is missing a required PC tile")
    tile_bounds_map = {t: tile_bounds(it) for t, it in items_probe.items()}
    seam_x = tile_bounds_map["T32NMM"][2]  # actual west-first raster switch, NOT overlap midpoint
    overlap_m = seam_x - tile_bounds_map["T32NNM"][0]
    log(f"Raster overlap: {overlap_m:g} m; actual NMM east-edge switch: {seam_x:g} m E")

    aoi_bounds_map, aoi_tiles, inside_map, transforms, read_bounds_map = {}, {}, {}, {}, {}
    for name, spec in settings["aois"].items():
        size_m = float(spec["size_m"])
        if size_m % 40:
            raise ValueError("Window width must be a multiple of 40 m for exact native-grid alignment")
        if spec["point_id"] == "seam_computed":
            _, my = tf.transform(*coords["mbe"])
            cy = round(my / 20.0) * 20.0
            h = size_m / 2.0
            bnds = (seam_x - h, cy - h, seam_x + h, cy + h)
        else:
            lon, lat = coords[spec["point_id"]]
            bnds = aoi_bounds(lon, lat, size_m, tf)
        aoi_bounds_map[name] = bnds
        read_bounds_map[name] = (bnds[0] - halo_m, bnds[1] - halo_m,
                                 bnds[2] + halo_m, bnds[3] + halo_m)
        aoi_tiles[name] = [t for t in TILES if box(*bnds).intersection(box(*tile_bounds_map[t])).area > 0]
        transforms[name] = from_origin(bnds[0], bnds[3], res, res)
        shape = (int(size_m / res), int(size_m / res))
        inside_map[name] = rasterize([(mapping(env_utm), 1)], out_shape=shape,
                                     transform=transforms[name], dtype="uint8").astype(bool)
        if not inside_map[name].any():
            raise ValueError(f"{name} does not intersect the established analytical envelope")
        log(f"AOI {name:12s} bounds=({bnds[0]:.0f},{bnds[1]:.0f},{bnds[2]:.0f},"
            f"{bnds[3]:.0f}) tiles={aoi_tiles[name]}, inside envelope={inside_map[name].mean():.1%}")

    cache_id = base_crop_cache_id(settings, PROJECT, env_files[-1], pts_files[-1], catalogue_path)
    cache_dir = PROJECT / settings["cache_path"] / cache_id
    cache_dir.mkdir(parents=True, exist_ok=True)
    existing_base_checksums = {
        p: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in cache_dir.iterdir() if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.(npz|json)", p.name)
    }
    previous_summary_path = OUT_DIR / f"compositing_summary_{RUN_DATE}.json"
    previous_summary = (json.loads(previous_summary_path.read_text(encoding="utf-8"))
                        if previous_summary_path.exists() else {})
    if (previous_summary.get("periods") != PERIODS
            or previous_summary.get("settings", {}).get("date_sampling") != settings["date_sampling"]):
        previous_summary = {}
    previous_failures = previous_summary.get("previous_attempt_failures", []) + previous_summary.get("failures", [])
    base_footprints = {
        a: rasterize([(mapping(unary_union([box(*tile_bounds_map[t]) for t in aoi_tiles[a]])), 1)],
                     out_shape=inside_map[a].shape, transform=transforms[a], dtype="uint8").astype(bool)
        for a in aoi_bounds_map
    }
    aoi_names = list(aoi_bounds_map)
    data: dict[str, dict] = {a: {} for a in aoi_names}
    src_rows, stats_rows, failures, cached_failures, new_base_dates = [], [], [], [], []
    env_options = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "GDAL_HTTP_TIMEOUT": "25",
                   "GDAL_HTTP_MAX_RETRY": "1", "GDAL_HTTP_RETRY_DELAY": "1",
                   "GDAL_CACHEMAX": 64 * 1024 * 1024}

    for di, date in enumerate(all_dates, 1):
        cache_path = cache_dir / (date + ".npz")
        cache_meta = cache_dir / (date + ".json")
        if cache_meta.exists():
            meta = json.loads(cache_meta.read_text(encoding="utf-8"))
            if meta["aois"]:
                with np.load(cache_path, allow_pickle=False) as saved:
                    for aoi in meta["aois"]:
                        data[aoi][date] = {
                            "bands": {b: saved[f"{aoi}_{b}"] for b in bands},
                            "masks": {m: saved[f"{aoi}_mask_{m}"] for m in ("primary", "strict", "buffered")},
                            "inside": inside_map[aoi],
                            "cross_tile_diff": meta["cross"].get(aoi, {}),
                        }
            src_rows.extend(meta["sources"])
            stats_rows.extend(meta["stats"])
            failures.extend(meta["failures"])
            cached_failures.extend(meta["failures"])
            log(f"[{di}/{len(all_dates)}] {date}: resumed crop cache ({len(meta['failures'])} recorded failures)")
            continue

        log(f"[{di}/{len(all_dates)}] {date}: reading small aligned windows")
        new_base_dates.append(date)
        raw = {a: {} for a in aoi_names}
        day_sources, day_failures, day_stats, day_cross = [], [], [], {}
        for tile in TILES:
            try:
                item = pc_item_for(date, tile)
                if item is None:
                    raise ValueError("No matching PC STAC item")
                props = item["properties"]
                xml_href = item["assets"]["product-metadata"]["href"]
                response = read_product_metadata(xml_href, sign)
                radiometry = parse_radiometry(response.text, bands, props["s2:processing_baseline"])
                here = [a for a in aoi_names if tile in aoi_tiles[a]]
                tile_arrays = {a: {"bands": {}} for a in here}
                for asset in assets:
                    href = item["assets"][asset]["href"]
                    with rasterio.Env(**env_options), rasterio.open(sign(href)) as src:
                        if str(src.crs) != ANALYSIS_CRS:
                            raise ValueError("Unexpected asset CRS")
                        native_res = abs(src.transform.a)
                        expected_res = res * 2 if asset in bands20 + ["SCL"] else res
                        if native_res != expected_res or src.nodata not in (None, 0):
                            raise ValueError(f"Unexpected native resolution/nodata: {native_res}")
                        for aoi in here:
                            arr = read_crop(src, read_bounds_map[aoi])
                            if asset != "SCL":
                                arr = decode_reflectance(arr, radiometry["quantification"],
                                                          radiometry["offsets"][asset])
                            if native_res == res * 2:
                                arr = nearest_upsample(arr)
                            expected_shape = tuple(n + 2 * halo_px for n in inside_map[aoi].shape)
                            if arr.shape != expected_shape:
                                raise ValueError("Resampled crop shape differs from fixed grid")
                            if asset == "SCL":
                                tile_arrays[aoi]["scl"] = arr
                            else:
                                tile_arrays[aoi]["bands"][asset] = arr
                for aoi in here:
                    raw[aoi][tile] = tile_arrays[aoi]
                day_sources.append({
                    "date": date, "sensing_datetime": props.get("datetime"), "tile": tile,
                    "item_id": item["id"], "platform": props.get("platform"),
                    "processing_baseline": props.get("s2:processing_baseline"),
                    "scene_cloud_pct": props.get("eo:cloud_cover"),
                    "cdse_scene_cloud_pct": cloud_lookup.get((date, tile)),
                    "quantification": radiometry["quantification"],
                    "boa_band_offsets": json.dumps(radiometry["offsets"], sort_keys=True),
                    "reflectance_conversion_factor_not_reapplied": props.get("s2:reflectance_conversion_factor"),
                    "product_metadata_url": xml_href,
                    "product_metadata_sha256": hashlib.sha256(response.content).hexdigest(),
                    "asset_urls_unsigned": json.dumps({b: item["assets"][b]["href"] for b in assets}),
                    "accessed_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "read_status": "ok", "licence": "Copernicus Sentinel data terms",
                })
            except Exception as e:  # failures are retained; they are not zero-cloud observations
                log(f"  {date} {tile}: failed ({type(e).__name__})")
                day_failures.append({"date": date, "tile": tile, "error_type": type(e).__name__})

        saved_arrays = {}
        for aoi in aoi_names:
            ordered = [raw[aoi][t] for t in TILES if t in raw[aoi]]
            if not ordered:
                day_stats.append({"aoi": aoi, "date": date, "status": "no_readable_tile"})
                continue
            result = select_clear_tiles(ordered, bands, reject_primary, strict_keep, buffer_m, res)
            result["bands"] = {b: arr[trim] for b, arr in result["bands"].items()}
            result["masks"] = {m: arr[trim] for m, arr in result["masks"].items()}
            result["source"], result["scl"] = result["source"][trim], result["scl"][trim]
            inside = inside_map[aoi]
            for mask in result["masks"].values():
                mask &= inside
            for arr in result["bands"].values():
                arr[~inside] = np.nan
            cross = {}
            if len(ordered) == 2:
                west, east = ordered
                both = inside.copy()
                for tile_data in ordered:
                    both &= qa_masks(tile_data["scl"], tile_data["bands"], reject_primary,
                                     strict_keep, buffer_m, res)["primary"][trim]
                if int(both.sum()) >= 100:
                    for b in bands10:
                        x, y = west["bands"][b][trim][both], east["bands"][b][trim][both]
                        diff = np.abs(x - y)
                        reference = max(float(np.median(np.abs((x + y) / 2))), 0.001)
                        cross[b] = {"n_px": int(both.sum()),
                                    "median_abs_diff_x1000": float(np.median(diff) * 1000),
                                    "p95_abs_diff_x1000": float(np.percentile(diff, 95) * 1000),
                                    "median_rel_pct": float(np.median(diff) / reference * 100)}
            result["cross_tile_diff"] = cross
            result["inside"] = inside
            data[aoi][date] = result
            day_cross[aoi] = cross
            for b in bands:
                saved_arrays[f"{aoi}_{b}"] = result["bands"][b]
            for m in result["masks"]:
                saved_arrays[f"{aoi}_mask_{m}"] = result["masks"][m]
            clouds = [s["scene_cloud_pct"] for s in day_sources if s["tile"] in raw[aoi]
                      and s["scene_cloud_pct"] is not None]
            row = {"aoi": aoi, "date": date, "year": int(date[:4]), "month": int(date[5:7]),
                   "tiles": ",".join(t for t in TILES if t in raw[aoi]),
                   "scene_cloud_pct": max(clouds) if clouds else None,
                   "pixels_inside_envelope": int(inside.sum()), "status": "ok"}
            row["scl_class_counts_by_tile"] = json.dumps({
                t: {str(int(c)): int(n) for c, n in zip(*np.unique(
                    raw[aoi][t]["scl"][trim][inside], return_counts=True))}
                for t in TILES if t in raw[aoi]}, sort_keys=True)
            for m in result["masks"]:
                row[f"clear_{m}"] = round(float(result["masks"][m][inside].mean()), 6)
            day_stats.append(row)
        if saved_arrays:
            np.savez_compressed(cache_path, **saved_arrays)
        cache_meta.write_text(json.dumps({"aois": [a for a in aoi_names if date in data[a]],
                                          "sources": day_sources, "stats": day_stats,
                                          "cross": day_cross, "failures": day_failures}, indent=2),
                              encoding="utf-8")
        src_rows.extend(day_sources)
        stats_rows.extend(day_stats)
        failures.extend(day_failures)
        log(f"  finished in {time.time() - t0:.0f}s total; {sum(date in data[a] for a in aoi_names)} AOIs read")

    # Recover only previously failed planned base tiles. Partial-day successful
    # mosaics stay immutable on disk; their accepted vectors keep priority.
    recovery_cache = cache_dir.parent / ("recovery_v1_" + cache_id)
    recovery_records, recovery_failures = [], []
    for date in sorted({r["date"] for r in cached_failures}):
        failed_tiles = {r["tile"] for r in cached_failures if r["date"] == date}
        extras = {a: [t for t in TILES if t in failed_tiles and t in aoi_tiles[a]]
                  for a in aoi_names}
        extras = {a: ts for a, ts in extras.items() if ts}
        recovery_settings = dict(settings, footprint_completion={
            "aoi_extra_tiles": extras,
            "purpose": "same-date recovery of a failed planned base-tile crop",
            "failure_scope": "failed_base_tile_recovery",
        })
        log(f"Recovering/resuming failed base tiles for {date}; valid cached vectors keep priority")
        with RecoveryTileReads(sign, env_options) as tile_reads:
            recovered = complete_same_date_records(
                data, stats_rows, [date], recovery_settings, aoi_bounds_map, inside_map,
                base_footprints, recovery_cache, pc_item_for, sign, read_crop, env_options,
                retry_failed=retry_failed, tile_reads=tile_reads)
        src_rows.extend(recovered["sources"])
        recovery_records.extend(recovered["records"])
        recovery_failures.extend(recovered["failures"])
        log(f"  {date}: {sum(row['status'] == 'ok' for row in recovered['records'])}/"
            f"{len(recovered['records'])} recovery crops readable")
    historical_pairs = {(r["date"], r["tile"]) for r in cached_failures}
    failures = [r for r in failures if (r["date"], r["tile"]) not in historical_pairs] + recovery_failures

    north_cache = supplement_cache_directory(PROJECT, settings, cache_id)
    prior_northern_failures = []
    for meta_file in north_cache.glob("*_T32NMN.json"):
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        if meta["status"] != "ok":
            prior_northern_failures.append({"date": meta["date"], "tile": meta["tile"],
                                           "error_type": meta.get("error_type"), "scope": "afi_complex_northern_supplement"})
        for attempt in meta.get("attempt_history", [])[:-1]:
            if attempt["status"] == "read_failed":
                prior_northern_failures.append({"date": meta["date"], "tile": meta["tile"],
                                               "error_type": attempt.get("error_type"), "scope": "afi_complex_northern_supplement"})
    log(f"Completing/resuming the northern Afi footprint on the same {len(all_dates)} sampled dates")
    completion = complete_same_date_records(
        data, stats_rows, all_dates, settings, aoi_bounds_map, inside_map, base_footprints,
        north_cache, pc_item_for, sign, read_crop, env_options, retry_failed=retry_failed)
    src_rows.extend(completion["sources"])
    failures.extend(completion["failures"])
    for tile, bnds in completion["tile_bounds"].items():
        tile_bounds_map[tile] = bnds
    for path, checksum in existing_base_checksums.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError("A pre-existing base crop was modified during completion/recovery")
    pd.DataFrame(completion["records"]).to_csv(
        OUT_DIR / f"compositing_footprint_completion_{RUN_DATE}.csv", index=False)
    pd.DataFrame(recovery_records).to_csv(
        OUT_DIR / f"compositing_base_recovery_{RUN_DATE}.csv", index=False)

    if not any(data[a] for a in aoi_names):
        log("ERROR: no AOI-date records assembled - aborting.")
        return 1
    stats_df = pd.DataFrame(stats_rows)
    stats_df.to_csv(OUT_DIR / f"compositing_date_stats_{RUN_DATE}.csv", index=False)
    pd.DataFrame(src_rows).to_csv(OUT_DIR / f"compositing_data_sources_{RUN_DATE}.csv", index=False)
    pd.DataFrame(failures, columns=["date", "tile", "error_type", "scope"]).to_csv(
        OUT_DIR / f"compositing_read_failures_{RUN_DATE}.csv", index=False)
    sample_union_area = unary_union([box(*b) for b in aoi_bounds_map.values()]).intersection(env_utm).area
    header_footprint_area = unary_union([box(*b) for b in tile_bounds_map.values()]).intersection(env_utm).area
    summary = {"run_date": RUN_DATE, "script": "notebooks/03_reflectance_compositing_pilot.py",
               "settings": settings, "crs": ANALYSIS_CRS, "grid_resolution_m": res,
               "envelope_bbox_wgs84": BBOX, "envelope_area_km2": env_utm.area / 1e6,
               "purposive_window_union_inside_envelope_km2": sample_union_area / 1e6,
               "purposive_fraction_of_envelope": sample_union_area / env_utm.area,
                "representative_probability_sample": False,
                "geometric_header_footprint_union_inside_envelope_km2": header_footprint_area / 1e6,
                "geometric_header_footprint_fraction_of_envelope": header_footprint_area / env_utm.area,
                "geometric_footprint_note": "Raster header intersections are not usable reflectance or a full-envelope quality assessment.",
                "dates_selected": all_dates, "periods": PERIODS,
                "failures": failures, "records_ok": int((stats_df["status"] == "ok").sum()),
                "records_expected": len(all_dates) * len(aoi_names),
                "previous_attempt_failures": list({json.dumps(r, sort_keys=True): r for r in
                    previous_failures + cached_failures + prior_northern_failures}.values()),
                "acquisition_recovery": {
                    "retry_failed_requested": retry_failed,
                    "previously_unstored_base_dates_acquired": new_base_dates,
                    "cached_failed_base_tile_attempts": len(cached_failures),
                    "recovery_window_records_ok": sum(r["status"] == "ok" for r in recovery_records),
                    "recovery_window_records_attempted": len(recovery_records),
                    "existing_base_crop_files_preserved_byte_for_byte": len(existing_base_checksums),
                    "source_priority": "preserved valid base vectors, then recovered failed tiles, then northern Afi fallback",
                    "note": "Recovered partial-day pairs are excluded from paired tile-difference diagnostics; dates still count once.",
                },
                "footprint_completion": {
                    "completed_and_recomputed": completion["completed_and_recomputed"],
                    "supplement_records_ok": sum(r["status"] == "ok" for r in completion["records"]),
                    "supplement_records_attempted": len(completion["records"]),
                    "all_required_supplement_records_read": all(r["status"] == "ok" for r in completion["records"]),
                    "primary_observations_added": sum(r["primary_observations_added"] for r in completion["records"]),
                    "added_outside_base_raster_footprint": sum(r["added_outside_base_raster_footprint"] for r in completion["records"]),
                    "added_within_base_raster_footprint": sum(r["added_within_base_raster_footprint"] for r in completion["records"]),
                    "records_table": f"compositing_footprint_completion_{RUN_DATE}.csv",
                },
               "baselines_observed": sorted(set(r["processing_baseline"] for r in src_rows)),
               "seam_x_epsg32632": seam_x, "raster_overlap_width_m": overlap_m,
               "tile_bounds_epsg32632": tile_bounds_map, "aois": {}}
    previews = {}
    available_dates = sorted(set(cat["date"]))
    for aoi in aoi_names:
        if not data[aoi]:
            continue
        inside = inside_map[aoi]
        completed_tiles = aoi_tiles[aoi] + settings["footprint_completion"]["aoi_extra_tiles"].get(aoi, [])
        geometric_footprint = rasterize([(mapping(unary_union([
            box(*tile_bounds_map[t]) for t in completed_tiles if t in tile_bounds_map])), 1)],
            out_shape=inside.shape, transform=transforms[aoi], dtype="uint8").astype(bool)
        entry = {"tiles": completed_tiles, "base_tiles": aoi_tiles[aoi],
                 "bounds_epsg32632": list(aoi_bounds_map[aoi]),
                 "pixels_inside_envelope": int(inside.sum()),
                 "base_omitted_raster_footprint_pixels_inside": int((inside & ~base_footprints[aoi]).sum()),
                 "base_omitted_raster_footprint_pct_inside": round(100 * float((~base_footprints[aoi])[inside].mean()), 2),
                 "completed_geometric_raster_footprint_pct_inside": round(100 * float(geometric_footprint[inside].mean()), 2)}
        for period, spec in PERIODS.items():
            local_windows = {"jan_feb": [1, 2]} if period.startswith("endpoint_") else windows
            for wname, months in local_windows.items():
                comp = composite_stack(data, aoi, period, months)
                if comp is None:
                    continue
                selected = [d for d in all_dates if spec["start"] <= d <= spec["end"] and int(d[5:7]) in months]
                records = [data[aoi][d] for d in comp["dates"]]
                sensitivity = {}
                for mode in ("strict", "buffered"):
                    counts = np.sum([r["masks"][mode] for r in records], axis=0)
                    sensitivity[mode] = obs_stats(counts, inside)
                entry[f"{period}_{wname}"] = {
                    "available_catalogue_dates": sum(spec["start"] <= d <= spec["end"] and int(d[5:7]) in months
                                                      for d in available_dates),
                    "selected_dates": len(selected), "read_dates": len(comp["dates"]),
                    "acquisition_dates": comp["dates"], "n_obs": obs_stats(comp["n_obs"], inside),
                     "sensitivity_n_obs": sensitivity,
                     "median_b02_mad": float(np.nanmedian(comp["mad"]["B02"][inside])),
                    "median_band_mad": {b: float(np.nanmedian(comp["mad"][b][inside])) for b in bands},
                    "temporal_support": temporal_support(comp["dates"], records, inside,
                                                         settings["composite"]["qc_min_observations"]),
                }
                if aoi in ("afi_complex", "okwangwo", "matrix_east") and period == "late_dry_season" and wname == "nov_feb":
                    for b in bands:
                        previews[f"{aoi}_{b}"] = comp["bands"][b]
                    previews[f"{aoi}_bounds"] = np.array(aoi_bounds_map[aoi])
                    previews[f"{aoi}_n_obs"] = comp["n_obs"]
                    previews[f"{aoi}_inside"] = inside
                    out_tif = OUT_DIR / f"preview_{aoi}_{period}_{RUN_DATE}.tif"
                    with rasterio.open(out_tif, "w", driver="GTiff", height=inside.shape[0],
                                       width=inside.shape[1], count=len(bands), dtype="float32",
                                       crs=ANALYSIS_CRS, transform=transforms[aoi], nodata=-9999,
                                       compress="deflate", predictor=3) as dst:
                        for i, b in enumerate(bands, 1):
                            dst.write(np.nan_to_num(comp["bands"][b], nan=-9999), i)
                            dst.set_band_description(i, b + " BOA reflectance (20m SWIR replicated)")
                        dst.update_tags(acquisition_dates=",".join(comp["dates"]),
                                        period_start=spec["start"], period_end=spec["end"],
                                        source="Copernicus Sentinel-2 L2A via Microsoft Planetary Computer",
                                        mask="primary SCL plus all-band nodata; coherent same-date vectors",
                                        radiometry="actual BOA XML quantification and offsets; conversion factor not reapplied",
                                        purpose="Stage-3 QC preview only; not classified land cover")
        summary["aois"][aoi] = entry

    if previews:
        previews["period"] = np.array("late_dry_season: 2023-11-01/2024-02-29")
        np.savez_compressed(OUT_DIR / f"composite_crops_{RUN_DATE}.npz", **previews)
    ok_stats = stats_df[stats_df["status"] == "ok"]
    summary["scene_vs_clear"] = {
        "n_pairs": len(ok_stats),
        "pearson_r_descriptive_only": float(ok_stats["scene_cloud_pct"].corr(ok_stats["clear_primary"])),
        "median_absolute_discrepancy_percentage_points": float(np.median(np.abs(
            100 * ok_stats["clear_primary"] - (100 - ok_stats["scene_cloud_pct"])))),
        "scene_ge20_but_clear_ge80": int(((ok_stats["scene_cloud_pct"] >= 20) & (ok_stats["clear_primary"] >= 0.8)).sum()),
        "scene_le20_but_clear_lt50": int(((ok_stats["scene_cloud_pct"] <= 20) & (ok_stats["clear_primary"] < 0.5)).sum()),
    }
    per_band = {}
    for rec in data["tile_seam"].values():
        for b, row in rec["cross_tile_diff"].items():
            per_band.setdefault(b, []).append(row)
    agg = {b: {"n_dates": len(rows),
               "median_abs_diff_x1000": float(np.median([r["median_abs_diff_x1000"] for r in rows])),
               "p95_abs_diff_x1000": float(np.median([r["p95_abs_diff_x1000"] for r in rows])),
               "median_rel_pct": float(np.median([r["median_rel_pct"] for r in rows])),
               "overlap_px_per_date": int(np.median([r["n_px"] for r in rows]))}
           for b, rows in per_band.items()}
    summary["seam_check"] = {"bands": agg, "scl_clear_both_tiles_only": True,
                              "note": "Paired same-date/same-pixel differences are diagnostic, not accuracy or an artefact bound"}

    run_cfg = {"run_date": RUN_DATE, "settings": settings, "cache_id": cache_id,
               "northern_supplement_cache": str(north_cache.relative_to(PROJECT)),
               "base_recovery_cache": str(recovery_cache.relative_to(PROJECT)),
               "retry_failed": retry_failed,
               "completion_helper_sha256": hashlib.sha256(
                   (PROJECT / "src/cross_river_gorilla/pilot_completion.py").read_bytes()).hexdigest(),
               "catalogue": settings["catalogue_path"],
               "catalogue_sha256": catalogue_sha,
               "dates_per_month_override": dates_per_month,
               "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "software": {"python": platform.python_version(), "numpy": np.__version__,
                            "pandas": pd.__version__, "rasterio": rasterio.__version__,
                            "gdal": rasterio.__gdal_version__, "matplotlib": matplotlib.__version__,
                            "geopandas": gpd.__version__, "pyproj": __import__("pyproj").__version__,
                            "scipy": __import__("scipy").__version__, "yaml": yaml.__version__},
               "preprocessing_sha256": hashlib.sha256(
                   (PROJECT / "src/cross_river_gorilla/preprocessing.py").read_bytes()).hexdigest(),
               "boundary_inputs_local_only": {"envelope": env_files[-1].name, "points": pts_files[-1].name},
               "mask_buffer_halo_m": halo_m,
               "elapsed_seconds": time.time() - t0}
    (OUT_DIR / f"compositing_run_config_{RUN_DATE}.json").write_text(json.dumps(run_cfg, indent=2), encoding="utf-8")
    (OUT_DIR / f"compositing_summary_{RUN_DATE}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    fig1_overview(aoi_bounds_map, aoi_tiles)
    if "okwangwo" in data and data["okwangwo"]:
        comp = composite_stack(data, "okwangwo", "late_dry_season", windows["nov_feb"])
        if comp is not None:
            fig2_example_composite(comp, "okwangwo", "2023/24", "Nov-Feb",
                                   aoi_bounds_map["okwangwo"], len(comp["dates"]))
            fig3_seasonal_comparison(data, "okwangwo", windows, ["early_dry_season", "late_dry_season"],
                                     aoi_bounds_map["okwangwo"])
    cov = {a: composite_stack(data, a, "late_dry_season", windows["nov_feb"])["n_obs"]
           for a in ("afi_complex", "okwangwo", "matrix_east")
           if a in data and data[a]
           and composite_stack(data, a, "late_dry_season", windows["nov_feb"])}
    if cov:
        fig4_coverage(cov, {a: aoi_bounds_map[a] for a in cov},
                      "2023/24", "Nov-Feb", {a: inside_map[a] for a in cov})
    if agg:
        comp = composite_stack(data, "tile_seam", "late_dry_season", windows["nov_feb"])
        if comp:
            fig8_seam_check(comp, aoi_bounds_map["tile_seam"], seam_x, agg)
    fig6_scene_vs_clear(ok_stats)
    fig7_valid_fraction_timeseries(ok_stats, all_dates)
    summary["figures"] = sorted(p.relative_to(FIG_DIR).as_posix()
                                for p in (FIG_DIR / f"stage3_{RUN_DATE}").glob("fig*.png"))
    (OUT_DIR / f"compositing_summary_{RUN_DATE}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    log(f"Pilot complete: {summary['records_ok']} AOI-date records, {len(failures)} recorded failures; "
        f"{time.time() - t0:.0f}s. No classification performed.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retry-failed", action="store_true",
                        help="One bounded pass over cached failed crops; never re-read a successful crop")
    parser.add_argument("--date", default=RUN_DATE, help="Separate evidence filename suffix YYYYMMDD")
    parser.add_argument("--dates-per-month", type=int, help="Smaller bounded repeat within the monthly sampling cap")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]{8}", args.date):
        parser.error("--date must be YYYYMMDD")
    RUN_DATE = args.date
    sys.exit(main(retry_failed=args.retry_failed, dates_per_month=args.dates_per_month))
