"""Comparable colour composites and a display-only JRC overlay for the target window."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon, Rectangle

from .sentinel2_target import PAIR_YEARS
from .visualization import map_frame, reflectance_rgb


ZOOM_M = 1200
TMF_PALETTE = {1: ("#289577", "Undisturbed TMF"), 2: ("#e8b327", "Degraded TMF"),
               3: ("#7c45b3", "Deforested"), 4: ("#56c7ef", "Regrowth"),
               5: ("#3478bd", "Water"), 6: ("#f5ebe0", "Other land cover")}
MARKERS = {"strict": ("+", "#00e7ef", "Undisturbed-only candidate"),
           "broad": ("x", "#ffe560", "Candidate including degraded forest")}


def zoom_bounds(bounds):
    x = (bounds[0] + bounds[2]) / 2
    y = (bounds[1] + bounds[3]) / 2
    half = ZOOM_M // 2
    return x - half, y - half, x + half, y + half


def show_reflectance(bands, support, infrared=False):
    """Fixed per-channel stretches; unsupported pixels are neutral gray."""
    if infrared:
        rgb = reflectance_rgb(bands["B08"] * (0.30 / 0.55), bands["B04"], bands["B03"])
    else:
        rgb = reflectance_rgb(bands["B04"], bands["B03"], bands["B02"])
    rgb[~support] = 0.73
    return rgb


def mark_candidates(ax, points, footprints=None):
    for key, (marker, color, _) in MARKERS.items():
        x, y = points[key]["utm"]
        if footprints is not None:
            ax.add_patch(Polygon(footprints[key], fill=False, color=color, lw=1.0, zorder=5))
        ax.scatter(x, y, marker=marker, color="black", s=67, linewidth=2.5, zorder=6)
        ax.scatter(x, y, marker=marker, color=color, s=54, linewidth=1.5, zorder=7)


def save_maps(folder, composites, support, bounds, points, dates, tmf, footprints):
    extent = (bounds[0], bounds[2], bounds[1], bounds[3])
    zoom = zoom_bounds(bounds)
    handles = [Line2D([], [], marker=marker, ls="None", color=color, markeredgewidth=1.8, label=label)
               for marker, color, label in MARKERS.values()]
    fig, axes = plt.subplots(2, 2, figsize=(10, 10))
    fig.subplots_adjust(top=0.88, bottom=0.13, left=0.055, right=0.96, hspace=0.14, wspace=0.08)
    for col, year in enumerate(PAIR_YEARS):
        for row, recipe in enumerate(("True colour", "Colour infrared")):
            ax = axes[row, col]
            rgb = show_reflectance(composites[year]["bands"], support, infrared=row == 1)
            ax.imshow(rgb, extent=extent, interpolation="nearest")
            ax.add_patch(Rectangle((zoom[0], zoom[1]), ZOOM_M, ZOOM_M, fill=False, color="white", ls="--", lw=0.9))
            mark_candidates(ax, points)
            map_frame(ax, bounds, 500)
            caption = ", ".join(date[5:] for date in dates[year])
            ax.set_title(f"{year}  |  {recipe}\n{caption if row == 0 else 'Near-infrared / red / green'}", loc="left", fontsize=9)
    fig.suptitle("Sentinel-2 surface reflectance at the Afi River bottleneck", fontsize=15, fontweight="bold", y=0.97)
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.076), ncol=2, fontsize=9, frameon=False,
               facecolor="#28323d", framealpha=1, labelcolor="#28323d")
    fig.text(0.06, 0.045, "3.2 km window; dashed box is the 1.2 km overlay extent. Same stretches and common three-date support.", fontsize=8)
    fig.text(0.06, 0.024, "Contains modified Copernicus Sentinel-2 data (2020, 2024); public Collection 1 COGs via Earth Search.", fontsize=8)
    fig.savefig(folder / "sentinel2_composite_panels.png", dpi=210, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(10, 10))
    fig.subplots_adjust(top=0.91, bottom=0.17, left=0.05, right=0.96, hspace=0.12, wspace=0.10)
    cmap = ListedColormap([color for color, _ in TMF_PALETTE.values()])
    norm = BoundaryNorm(np.arange(0.5, 7.5), cmap.N)
    for col, year in enumerate(PAIR_YEARS):
        cir = show_reflectance(composites[year]["bands"], support, infrared=True)
        for row in range(2):
            ax = axes[row, col]
            ax.imshow(cir, extent=extent, interpolation="nearest")
            if row == 1:
                ax.imshow(np.ma.masked_where((tmf[year] < 1) | ~support, tmf[year]), extent=extent,
                          cmap=cmap, norm=norm, alpha=0.47, interpolation="nearest")
            mark_candidates(ax, points, footprints)
            map_frame(ax, zoom, 200)
            ax.set_title(f"{year}  |  {'Sentinel-2 colour infrared' if row == 0 else 'JRC annual classes over Sentinel-2'}",
                         loc="left", fontsize=10)
    inside_codes = set()
    west, south, east, north = bounds
    rows = slice(round((north - zoom[3]) / 10), round((north - zoom[1]) / 10))
    cols = slice(round((zoom[0] - west) / 10), round((zoom[2] - west) / 10))
    for year in PAIR_YEARS:
        inside_codes.update(np.unique(tmf[year][rows, cols]))
    handles.extend(Patch(facecolor=color, label=label) for code, (color, label) in TMF_PALETTE.items() if code in inside_codes)
    fig.suptitle("JRC forest condition and the Afi River bottleneck", fontsize=15, fontweight="bold", y=0.97)
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.105), ncol=3, fontsize=8.5, frameon=False)
    fig.text(0.06, 0.068, "The same 2024 markers and native JRC squares are shown in both years. JRC classes are aligned for display only.", fontsize=8)
    fig.text(0.06, 0.047, "Sentinel-2 reveals vegetation and openings at 10 m; the annual JRC map has nominal 30 m cells.", fontsize=8)
    fig.text(0.06, 0.026, "Contains modified Copernicus Sentinel-2 data (2020, 2024); source: EC JRC, TMF v1.2025.", fontsize=8)
    fig.savefig(folder / "jrc_tmf_overlay.png", dpi=220, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)
