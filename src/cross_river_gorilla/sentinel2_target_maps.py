"""Comparable colour composites and a display-only JRC overlay for the target window.

Figure conventions follow ``tmf_maps``: left-aligned bold titles, shared class hues,
scale bar and grid north arrow on every panel, and provenance lines under the panels.
"""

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
DPI = 300
# Same hue families as tmf_maps.CONDITION; tones 1-3 are lightened so they stay
# readable at partial opacity over the colour-infrared imagery.
TMF_PALETTE = {1: ("#2e8b62", "Undisturbed TMF"), 2: ("#b6b44a", "Degraded TMF"),
               3: ("#d4674a", "Deforested"), 4: ("#69bca7", "Regrowth"),
               5: ("#3b80ac", "Water"), 6: ("#ded9d5", "Other land cover")}
MARKERS = {"strict": ("+", "#00e7ef", "Undisturbed-only candidate"),
           "broad": ("x", "#ffe560", "Candidate including degraded forest")}
MARKER_LABELS = {"strict": "Undisturbed-only candidate (1 native JRC cell)",
                 "broad": "Candidate including degraded forest (7 × 7 native cells)"}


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
    """Draw both candidate markers with a dark under-stroke so they stay visible."""
    for key, (marker, color, _) in MARKERS.items():
        x, y = points[key]["utm"]
        if footprints is not None:
            ax.add_patch(Polygon(footprints[key], fill=False, color=color, lw=1.6, zorder=5))
        ax.scatter(x, y, marker=marker, color="black", s=150, linewidth=3.6, zorder=6)
        ax.scatter(x, y, marker=marker, color=color, s=95, linewidth=2.2, zorder=7)


def marker_handles():
    """Legend entries matching the drawn candidate markers."""
    return [Line2D([], [], marker=marker, ls="None", color=color, markeredgewidth=2.6,
                   markersize=10, label=MARKER_LABELS[key])
            for key, (marker, color, _) in MARKERS.items()]


def _polygons(geom):
    parts = geom.geoms if hasattr(geom, "geoms") else [geom]
    return [part for part in parts if part.geom_type == "Polygon" and not part.is_empty]


def add_locator(fig, locator, position=(0.735, 0.872, 0.24, 0.112)):
    """Add a Nigeria + Afi River locator pair to the figure header.

    ``locator`` holds WGS 84 geometries: ``nigeria``, ``envelope``, ``sites``
    (name -> geometry) and ``window`` (WGS 84 bounds of the Sentinel-2 window).
    Returns False without drawing when the boundary inputs are unavailable.
    """
    if not locator:
        return False
    nigeria, envelope, sites, window = (locator[key] for key in ("nigeria", "envelope", "sites", "window"))
    left, bottom, width, height = position
    ax_ng = fig.add_axes([left, bottom, width * 0.44, height])
    ax_zm = fig.add_axes([left + width * 0.53, bottom, width * 0.47, height])
    outline = dict(lw=0.9, ec="#455a64")

    for part in _polygons(nigeria):
        ax_ng.fill(*part.exterior.xy, color="#e3e8ec", **outline)
    centre = envelope.centroid
    ax_ng.scatter([centre.x], [centre.y], s=44, facecolor="none", edgecolor="#c62828", lw=1.6, zorder=3)
    ax_ng.scatter([centre.x], [centre.y], s=11, color="#c62828", zorder=4)
    ax_ng.set_title("Nigeria", fontsize=8.5, fontweight="bold", pad=2)
    ax_ng.set(xticks=[], yticks=[], aspect="equal")

    west, south, east, north = window
    cx, cy = (west + east) / 2, (south + north) / 2
    half = 3.0 * max(east - west, north - south)
    for name, geom in sites.items():
        highlight = name == "Afi River"
        for part in _polygons(geom):
            ax_zm.fill(*part.exterior.xy, color="#a5d6b9" if highlight else "#e3ece7",
                       ec="#2e5f4f" if highlight else "#78909c", lw=1.2 if highlight else 0.7, zorder=2)
    for part in _polygons(envelope):
        ax_zm.plot(*part.exterior.xy, color="#c62828", ls="--", lw=1.3, zorder=3)
    ax_zm.add_patch(Rectangle((west, south), east - west, north - south, fill=False,
                              edgecolor="#c62828", lw=2.6, zorder=4))
    ax_zm.text(cx, south - 0.17 * (north - south), "Sentinel-2 window", ha="center", va="top",
               fontsize=7, color="#c62828", fontweight="bold", zorder=5)
    ax_zm.set_title("Afi River FR", fontsize=8.5, fontweight="bold", pad=2)
    ax_zm.set(xlim=(cx - half, cx + half), ylim=(cy - half, cy + half),
              xticks=[], yticks=[], aspect="equal")
    for ax in (ax_ng, ax_zm):
        for spine in ax.spines.values():
            spine.set_color("#455a64")
            spine.set_linewidth(1.0)
    return True


def save_maps(folder, composites, support, bounds, points, dates, tmf, footprints, locator=None):
    extent = (bounds[0], bounds[2], bounds[1], bounds[3])
    zoom = zoom_bounds(bounds)
    handles = marker_handles()
    handles.append(Line2D([], [], color="#6b7280", ls="--", lw=1.6, label="1.2 km overlay extent (dashed)"))
    fig, axes = plt.subplots(2, 2, figsize=(11, 10.4))
    fig.subplots_adjust(top=0.865, bottom=0.15, left=0.05, right=0.965, hspace=0.17, wspace=0.06)
    locator_drawn = add_locator(fig, locator)
    for col, year in enumerate(PAIR_YEARS):
        for row, recipe in enumerate(("True colour", "Colour infrared")):
            ax = axes[row, col]
            rgb = show_reflectance(composites[year]["bands"], support, infrared=row == 1)
            ax.imshow(rgb, extent=extent, interpolation="nearest")
            ax.add_patch(Rectangle((zoom[0], zoom[1]), ZOOM_M, ZOOM_M, fill=False, color="white", ls="--", lw=1.1))
            mark_candidates(ax, points)
            map_frame(ax, bounds, 500)
            caption = ", ".join(date[5:] for date in dates[year])
            ax.set_title(rf"$\bf{{{year}}}$  |  {recipe}" + "\n" +
                         (caption if row == 0 else "Near-infrared / red / green"),
                         loc="left", fontsize=9.5)
    fig.suptitle("Sentinel-2 surface reflectance at the Afi River bottleneck",
                 x=0.03, y=0.975, ha="left", fontsize=15, fontweight="bold", color="#23313e")
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.088), ncol=3,
               fontsize=9, frameon=False, labelcolor="#28323d")
    fig.text(0.05, 0.056, "3.2 km window on UTM zone 32N (EPSG:32632) at 10 m; dashed box marks the 1.2 km overlay extent. "
                          "Identical stretches in both years; every pixel keeps at least three dates per year.",
             fontsize=8, color="#37474f")
    fig.text(0.05, 0.034, "Thin haze remains in part of the 2020 composite (19 February acquisition) and 3 February 2024 is low contrast; "
                          "the screen removes SCL cloud and shadow only.", fontsize=8, color="#37474f")
    fig.text(0.05, 0.012, "Contains modified Copernicus Sentinel-2 data (2020, 2024); public Collection 1 COGs via Earth Search. "
                          + ("Locator: Nigeria ADM0 (geoBoundaries gbOpen, CC BY 4.0) and WDPCA working boundaries. "
                             if locator_drawn else ""), fontsize=8, color="#37474f")
    fig.savefig(folder / "sentinel2_composite_panels.png", dpi=DPI, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(10.6, 11.0))
    fig.subplots_adjust(top=0.90, bottom=0.24, left=0.05, right=0.965, hspace=0.16, wspace=0.06)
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
            ax.set_title(rf"$\bf{{{year}}}$  |  " +
                         ("Sentinel-2 colour infrared (10 m)" if row == 0 else "JRC annual classes (30 m) over Sentinel-2"),
                         loc="left", fontsize=10)
    inside_codes = set()
    west, south, east, north = bounds
    rows = slice(round((north - zoom[3]) / 10), round((north - zoom[1]) / 10))
    cols = slice(round((zoom[0] - west) / 10), round((zoom[2] - west) / 10))
    for year in PAIR_YEARS:
        inside_codes.update(np.unique(tmf[year][rows, cols]))
    class_handles = [Patch(facecolor=color, label=label) for code, (color, label) in TMF_PALETTE.items()
                     if code in inside_codes]
    fig.suptitle("JRC forest condition and the Afi River bottleneck",
                 x=0.03, y=0.975, ha="left", fontsize=15, fontweight="bold", color="#23313e")
    fig.legend(handles=marker_handles(), loc="lower center", bbox_to_anchor=(0.5, 0.165), ncol=2,
               fontsize=9, frameon=False, title="Candidate markers (fixed 2024 locations)", title_fontsize=9)
    fig.legend(handles=class_handles, loc="lower center", bbox_to_anchor=(0.5, 0.100),
               ncol=max(1, len(class_handles)), fontsize=9, frameon=False,
               title="JRC TMF annual classes (nominal 30 m, aligned for display)", title_fontsize=9)
    fig.text(0.05, 0.062, "Sentinel-2 is observed at 10 m and JRC TMF classes have nominal 30 m cells; both are shown on "
                          "UTM zone 32N (EPSG:32632). This overlay is a visual comparison, not an independent accuracy assessment.",
             fontsize=8, color="#37474f")
    fig.text(0.05, 0.040, "The same 2024 markers and native JRC squares are shown in both years. Class hues match the landscape "
                          "maps; tones 1-3 are lightened for transparency.", fontsize=8, color="#37474f")
    fig.text(0.05, 0.018, "Contains modified Copernicus Sentinel-2 data (2020, 2024); source: EC JRC, TMF v1.2025 "
                          "(Vancutsem et al., 2021). Working site outlines: UNEP-WCMC / IUCN.", fontsize=8, color="#37474f")
    fig.savefig(folder / "jrc_tmf_overlay.png", dpi=DPI, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)
