r"""Stage 3, Task F: build the remaining evidence figures from saved pilot crops.

Reproducible, offline and bounded: reads only
``outputs/compositing/composite_crops_20261125.npz`` (no network, no raw
archives) and writes two figures to ``outputs/figures``:

* ``fig2_example_reflectance_composite_20261127.png`` — true-colour
  (B04/B03/B02) preview of the late-dry-season composite for three pilot
  windows.
* ``fig4_valid_observation_coverage_20261127.png`` — usable-observation
  count per pixel for the same windows, with cells outside the analytical
  envelope masked (they are not "zero observations", they are out of area).

Both figures carry CRS, source/period text, a scale bar and a north arrow.
Figure 4 also has a colour bar for the observation counts.

Run from the workspace root:

    .\.venv\Scripts\python.exe "flood cross river/habitat conservation/cross-river-gorilla-forest-connectivity/notebooks/06_stage3_figures.py"
"""

from __future__ import annotations

import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import Normalize, to_rgb  # noqa: E402
from matplotlib.patches import FancyArrowPatch  # noqa: E402
from matplotlib.patheffects import withStroke  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
CROPS = PROJECT / "outputs" / "compositing" / "composite_crops_20261125.npz"
FIGDIR = PROJECT / "outputs" / "figures"
RUN = "20261127"
CRS_LABEL = "EPSG:32632 (WGS 84 / UTM zone 32N)"
WINDOWS = ["afi_complex", "okwangwo", "matrix_east"]
OUTSIDE_COLOR = "#d9d9d9"


def window_geometry(d, window):
    left, bottom, right, top = (float(v) for v in d[f"{window}_bounds"])
    height, width = d[f"{window}_B04"].shape
    px = (right - left) / width
    return (left, bottom, right, top), height, width, px


def stretch(rgb, lo=2, hi=98):
    out = np.empty_like(rgb, dtype="float32")
    for i in range(rgb.shape[2]):
        band = rgb[:, :, i]
        finite = np.isfinite(band)
        if not finite.any():
            out[:, :, i] = 0
            continue
        a, b = np.percentile(band[finite], [lo, hi])
        out[:, :, i] = np.clip((band - a) / (b - a + 1e-9), 0, 1)
    return out


def decorate(ax, extent, height, width, px, panel_title, subtitle):
    """Scale bar, north arrow and axis framing in map units (metres)."""
    left, bottom, right, top = extent
    w_m, h_m = right - left, top - bottom
    ax.set_title(panel_title, fontsize=10.5, pad=6)
    ax.text(0.5, 0.985, subtitle, transform=ax.transAxes, ha="center",
            va="top", fontsize=8, color="white",
            bbox=dict(facecolor="black", alpha=0.45, pad=1.5,
                      edgecolor="none"))
    # scale bar (1 km, or half the window for very small crops)
    bar_m = 1000.0 if width * px >= 2000 else width * px / 2
    x0 = left + 0.05 * w_m
    y = top - 0.07 * h_m
    ax.plot([x0, x0 + bar_m], [y, y], color="white", lw=3,
            solid_capstyle="butt")
    ax.plot([x0, x0 + bar_m], [y, y], color="black", lw=1.4,
            solid_capstyle="butt")
    ax.text(x0 + bar_m / 2, y - 0.035 * h_m, f"{bar_m / 1000:g} km",
            ha="center", va="top", fontsize=8.5, color="white",
            bbox=dict(facecolor="black", alpha=0.45, pad=1.0,
                      edgecolor="none"))
    # north arrow
    ax.add_patch(FancyArrowPatch((left + 0.94 * w_m, bottom + 0.87 * h_m),
                                 (left + 0.94 * w_m, bottom + 0.96 * h_m),
                                 arrowstyle="-|>", mutation_scale=14,
                                 color="white", lw=2, zorder=6,
                                 path_effects=[withStroke(linewidth=3.4, foreground="black")]))
    ax.text(left + 0.94 * w_m, bottom + 0.84 * h_m, "N", ha="center",
            va="top", fontsize=9.5, color="white", fontweight="bold",
            bbox=dict(facecolor="black", alpha=0.45, pad=1.0,
                      edgecolor="none"))
    ax.set_xlim(left, right)
    ax.set_ylim(bottom, top)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines:
        ax.spines[side].set_edgecolor("#333333")
        ax.spines[side].set_linewidth(1.0)


def caption(fig, lines, y0=0.045, dy=0.028):
    wrapped = []
    for line in lines:
        wrapped.extend(wrap(line))
    for i, line in enumerate(wrapped):
        fig.text(0.5, y0 + (len(wrapped) - 1 - i) * dy, line, ha="center",
                 va="bottom", fontsize=7.8, color="#333333")


def wrap(text, width=132):
    return textwrap.wrap(text, width=width)


def main():
    FIGDIR.mkdir(parents=True, exist_ok=True)
    d = np.load(CROPS, allow_pickle=False)
    period_label = str(d["period"]).replace("/", " to ")
    period = period_label.split(": ", 1)[-1]
    manifest = {"run": RUN, "source": CROPS.name, "period": period_label,
                "windows": {}, "crs": CRS_LABEL, "figures": []}

    # ---------------- Figure 2: example true-colour composite --------------
    fig, axes = plt.subplots(1, len(WINDOWS), figsize=(14.5, 5.4))
    for ax, window in zip(axes, WINDOWS):
        extent, height, width, px = window_geometry(d, window)
        rgb = np.dstack([d[f"{window}_B04"], d[f"{window}_B03"],
                         d[f"{window}_B02"]])
        rgb = stretch(rgb)
        inside = d[f"{window}_inside"]
        rgb[inside & (d[f"{window}_n_obs"] == 0)] = 0.04
        rgb[~inside] = to_rgb(OUTSIDE_COLOR)
        # imshow wants (left, right, bottom, top); decorate keeps map order
        ax.imshow(rgb,
                  extent=(extent[0], extent[2], extent[1], extent[3]),
                  interpolation="nearest")
        decorate(ax, extent, height, width, px,
                 panel_title=window.replace("_", " ").title(),
                 subtitle="true colour B04/B03/B02 (2–98 % stretch)")
        manifest["windows"].setdefault(window, {})["pixel_size_m"] = px
    fig.suptitle("Example Sentinel-2 L2A reflectance composite, late dry season "
                 f"({period})", fontsize=13, y=0.975)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.23,
                        wspace=0.06)
    caption(fig, [
        "Source: Sentinel-2 Level-2A via Microsoft Planetary Computer STAC + SAS-signed window reads; "
        f"masked-median composite of usable observations; {CRS_LABEL}; 5.12 km pilot windows.",
        "Grey: outside the analytical envelope. RGB is contrast-stretched per window for display.",
        "Pilot preview only — not a classified map, not an accuracy result, and not evidence of gorilla presence, "
        "movement or occupancy.",
    ], y0=0.04, dy=0.032)
    out2 = FIGDIR / f"fig2_example_reflectance_composite_{RUN}.png"
    fig.savefig(out2, dpi=200)
    plt.close(fig)
    manifest["figures"].append(out2.name)

    # ---------------- Figure 4: usable-observation coverage ----------------
    masked = {}
    for window in WINDOWS:
        n = d[f"{window}_n_obs"].astype("float32")
        inside = d[f"{window}_inside"].astype(bool)
        n = np.where(inside, n, np.nan)  # out-of-area cells are not zero
        masked[window] = n
    finite = np.concatenate([v[np.isfinite(v)] for v in masked.values()])
    norm = Normalize(vmin=float(finite.min()), vmax=float(finite.max()))

    fig = plt.figure(figsize=(14.5, 5.4))
    cmap = plt.get_cmap("viridis").copy()
    cmap.set_bad(color=OUTSIDE_COLOR)  # out-of-envelope cells read as "no data"
    axes = [fig.add_subplot(1, len(WINDOWS), i + 1) for i in range(len(WINDOWS))]
    for ax, window in zip(axes, WINDOWS):
        extent, height, width, px = window_geometry(d, window)
        n = masked[window]
        im = ax.imshow(n, extent=(extent[0], extent[2], extent[1], extent[3]),
                       cmap=cmap, norm=norm, interpolation="nearest")
        decorate(ax, extent, height, width, px,
                 panel_title=window.replace("_", " ").title(),
                 subtitle=(f"usable observations per pixel "
                           f"(min {int(np.nanmin(n))}, max {int(np.nanmax(n))})"))
    fig.subplots_adjust(left=0.02, right=0.90, top=0.84, bottom=0.23,
                        wspace=0.06)
    cbar_ax = fig.add_axes([0.915, 0.27, 0.014, 0.54])
    cbar = fig.colorbar(im, cax=cbar_ax)
    cbar.set_label("usable observations per pixel", fontsize=9)
    fig.suptitle("Valid-observation coverage of the late dry-season composite",
                 fontsize=13, y=0.975)
    caption(fig, [
        f"Source: {CROPS.name} — count of usable, QA-screened observations entering the masked median; "
        f"period {period}; {CRS_LABEL}. Grey cells lie outside the analytical envelope (no data expected), not zero observations.",
        "Coverage counts only — this is not accuracy: no independent reference labels exist at this stage "
        "(see reference_data_assessment.md).",
    ], y0=0.04, dy=0.032)
    out4 = FIGDIR / f"fig4_valid_observation_coverage_{RUN}.png"
    fig.savefig(out4, dpi=200)
    plt.close(fig)
    manifest["figures"].append(out4.name)

    manifest_path = FIGDIR / f"figure_manifest_{RUN}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    for name in manifest["figures"]:
        print("wrote", FIGDIR / name)
    print("wrote", manifest_path)
    d.close()


if __name__ == "__main__":
    main()
