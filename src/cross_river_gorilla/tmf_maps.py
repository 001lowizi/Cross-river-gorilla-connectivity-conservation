"""Figures for the JRC landscape assessment, on the native WGS 84 grid."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from .tmf_analysis import GEOD, SITE_IDS


ATTRIBUTION = ("Grid: EPSG:4326 (native JRC TMF). Source: EC JRC, TMF v1.2025 (Vancutsem et al., 2021). "
               "Working site outlines: UNEP-WCMC / IUCN.")
CONDITION = [
    ("#145537", "Undisturbed TMF"), ("#a5aa45", "Degraded TMF"), ("#ce4c33", "Deforested land"),
    ("#69bca7", "TMF regrowth"), ("#3b80ac", "Water"), ("#ded9d5", "Other land cover"),
]


def _draw(ax, values, grid, regions, **style):
    west, south, east, north = grid.bounds
    width, height = east - west, north - south
    cm = ax.imshow(values, extent=(west, east, south, north), interpolation="nearest", **style)
    line_outline = [patheffects.withStroke(linewidth=1.6, foreground="white")]
    for name in SITE_IDS:
        geom = regions[name]
        parts = geom.geoms if hasattr(geom, "geoms") else [geom]
        for part in parts:
            if part.geom_type == "Polygon":
                x, y = part.exterior.xy
                ax.plot(x, y, color="#253340", linewidth=0.6, alpha=0.85, path_effects=line_outline)
        point = geom.representative_point()
        label = "Mbe" if name == "Mbe Mountains" else name
        ax.text(point.x, point.y, label, ha="center", va="center", fontsize=7.2, color="#23313e",
                path_effects=[patheffects.withStroke(linewidth=2.4, foreground="white")])

    bar_x, bar_y = west + 0.05 * width, south + 0.07 * height
    bar_end, _, _ = GEOD.fwd(bar_x, bar_y, 90, 5_000)
    ax.plot([bar_x, bar_end], [bar_y, bar_y], color="#1f2730", lw=1.7)
    ax.text((bar_x + bar_end) / 2, bar_y + 0.026 * height, "5 km", ha="center", fontsize=8)
    ax.annotate("N", xy=(0.92, 0.83), xytext=(0.92, 0.92), xycoords="axes fraction",
                ha="center", va="center", fontsize=9, path_effects=line_outline,
                arrowprops={"arrowstyle": "<-", "path_effects": line_outline})
    h, v = grid.face_lengths()
    ax.set(xlim=(west, east), ylim=(south, north), xticks=[], yticks=[], aspect=float(v.mean() / h.mean()))
    for spine in ax.spines.values():
        spine.set_color("#aab2b8")
    return cm


def _coded(ax, values, grid, regions, palette):
    colors = ListedColormap([color for color, _ in palette])
    norm = BoundaryNorm(np.arange(0.5, len(palette) + 1.5), colors.N)
    return _draw(ax, values, grid, regions, cmap=colors, norm=norm)


def _save(fig, out, title, caption, palette, columns):
    fig.suptitle(title, x=0.05, ha="left", fontsize=16, fontweight="bold", color="#23313e")
    fig.legend(handles=[Patch(facecolor=color, edgecolor="#aab2b8", label=label) for color, label in palette],
               loc="lower left", bbox_to_anchor=(0.045, 0.070), ncol=columns, fontsize=8.5, frameon=False)
    fig.text(0.05, 0.046, caption, fontsize=8.5, color="#37474f")
    fig.text(0.05, 0.022, ATTRIBUTION, fontsize=8.5, color="#37474f")
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)


def condition_map(out, layers, valid, grid, regions):
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.1))
    fig.subplots_adjust(left=0.05, right=0.97, top=0.88, bottom=0.22, wspace=0.06)
    for ax, year in zip(axs, (2020, 2024)):
        _coded(ax, np.ma.masked_where(~valid, layers[year]), grid, regions, CONDITION)
        ax.set_title(str(year), loc="left", fontsize=11, fontweight="bold")
    _save(fig, out, "Mapped tropical moist forest condition | 2020 and 2024",
          "Nigerian Cross River landscape. Native nominal 30 m annual classes on common valid support.", CONDITION, 3)


def disturbance_map(out, first, rate, valid, grid, regions):
    fig, axs = plt.subplots(2, 2, figsize=(10.8, 9.0))
    fig.subplots_adjust(left=0.05, right=0.97, top=0.91, bottom=0.15, wspace=0.07, hspace=0.22)
    palette = [("#e7e9e7", "No such transition"), ("#f4c069", "2021"),
               ("#e48244", "2022"), ("#b74037", "2023"), ("#792552", "2024")]
    for ax, code, title in zip(axs.flat, (1, 2, 3), (
        "A  Degradation (undisturbed to degraded)", "B  Deforestation (forest or regrowth to deforested)",
        "C  Regrowth (deforested to regrowth)",
    )):
        _coded(ax, np.ma.masked_where(~valid, first[code] + 1), grid, regions, palette)
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")

    ax = axs.flat[3]
    ax.set_facecolor("white")
    scale = _draw(ax, np.ma.masked_invalid(rate), grid, regions, cmap="YlOrRd", vmin=0,
                  vmax=max(1, float(np.nanmax(rate))))
    bar = fig.colorbar(scale, ax=ax, fraction=0.04, pad=0.018)
    bar.set_label("% of valid cell area", fontsize=9)
    bar.ax.tick_params(labelsize=8)
    ax.set_title("D  Concentration of degradation or deforestation", loc="left", fontsize=11, fontweight="bold")
    _save(fig, out, "Mapped changes in forest condition | 2020–2024",
          "A–C: first annual transition to each mapped condition. D: area share with either disturbance in 0.05° cells with ≥25% valid coverage.",
          palette, 5)


def continuity_map(out, panels, grid, regions):
    fig, axs = plt.subplots(2, 2, figsize=(10.7, 8.7))
    fig.subplots_adjust(left=0.05, right=0.97, top=0.91, bottom=0.13, wspace=0.06, hspace=0.21)
    palette = [("#e7e9e7", "Other valid cells"), ("#ed9b4b", "Other retained forest patches"),
               ("#145537", "Largest retained forest patch")]
    for ax, (title, layer) in zip(axs.flat, panels.items()):
        _coded(ax, np.ma.masked_equal(layer, 0), grid, regions, palette)
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    _save(fig, out, "Continuous mapped forest | 2020 and 2024",
          "Nominal 30 m grain, four side neighbours, minimum patch area 0.5 ha. Colours indicate map components.", palette, 3)


def bottleneck_map(out, layers, valid, grid, regions, panels, cutoff_cells):
    """Draw diagnostic routes and the limiting sections identified along them."""
    fig, axs = plt.subplots(2, 2, figsize=(12.0, 9.8))
    fig.subplots_adjust(left=0.04, right=0.98, top=0.91, bottom=0.15, wspace=0.07, hspace=0.19)
    palette = [("#8bb49d", "Undisturbed TMF"), ("#dbc384", "Degraded TMF"), ("#e9e6e4", "Other valid cover")]
    types = {"between wider components": ("o", "#bd302e"), "site contact": ("D", "#7246aa")}
    titles = {"strict": "Undisturbed TMF", "broad": "Undisturbed + degraded TMF"}
    longitude, latitude = grid.centres()
    for ax, ((year, definition), routes) in zip(axs.flat, panels.items()):
        values = np.minimum(layers[year], 3)
        _coded(ax, np.ma.masked_where(~valid, values), grid, regions, palette)
        ax.set_title(f"{year} | {titles[definition]}", loc="left", fontsize=11, fontweight="bold")
        selected = [(w, route) for w, route in routes if w < cutoff_cells]
        if not selected and routes:
            lowest = min(w for w, _ in routes)
            selected = [(w, route) for w, route in routes if w == lowest]
        marked = set()
        for _, route in selected:
            rows, cols = route.cells.T
            ax.plot(longitude[cols], latitude[rows], lw=1.15, color="#214b70", alpha=0.78, zorder=3)
            for kind, cells in route.sections:
                r, c = cells[len(cells) // 2]
                if (kind, r, c) in marked:
                    continue
                marked.add((kind, r, c))
                marker, color = types[kind]
                ax.scatter(longitude[c], latitude[r], marker=marker, facecolor=color, edgecolor="white",
                           linewidth=0.7, s=32, zorder=4)
    handles = [Patch(facecolor=color, label=name) for color, name in palette]
    handles.append(Line2D([], [], color="#214b70", label="Representative forest route"))
    handles.extend(Line2D([], [], marker=marker, color=color, ls="None", label=label) for label, (marker, color)
                   in (("Potential bottleneck", types["between wider components"]), ("Limiting site contact", types["site contact"])))
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.035, 0.068), ncol=3, fontsize=9, frameon=False)
    fig.suptitle("Where mapped forest connections narrow", x=0.04, ha="left", fontsize=16, fontweight="bold", color="#23313e")
    fig.text(0.04, 0.049, f"Shown: routes for pairs that fail the {cutoff_cells}-cell width test; if none fail, the narrowest pair(s).",
             fontsize=9, color="#37474f")
    fig.text(0.04, 0.031, "Lines and markers show raster measurements. A segment may be shared by several pairs.",
             fontsize=8.5, color="#37474f")
    fig.text(0.04, 0.014, ATTRIBUTION, fontsize=8.5, color="#37474f")
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)
