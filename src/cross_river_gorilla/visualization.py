"""Figure helpers reconstructed for the Stage-3 reflectance pilot."""

from textwrap import fill

import matplotlib.pyplot as plt
from matplotlib import patheffects
import numpy as np


def reflectance_rgb(red, green, blue):
    """Use the same 0–0.30 reflectance stretch and gamma 1.8 for every season."""
    rgb = np.stack([red, green, blue], axis=-1)
    return np.clip(np.nan_to_num(rgb, nan=0.0) / 0.30, 0.0, 1.0) ** (1.0 / 1.8)


def map_frame(ax, bounds, bar_m):
    """Frame a UTM map with an in-bounds scale bar and grid north arrow."""
    left, bottom, right, top = bounds
    width, height = right - left, top - bottom
    x, y = left + 0.06 * width, bottom + 0.06 * height
    bar_m = min(bar_m, width / 2)
    outline = [patheffects.withStroke(linewidth=2.5, foreground="black")]
    ax.plot([x, x + bar_m], [y, y], color="white", lw=2, path_effects=outline)
    ax.text(x + bar_m / 2, y + 0.024 * height, f"{bar_m / 1000:g} km",
            color="white", ha="center", va="bottom", fontsize=8, path_effects=outline)
    ax.annotate("N", xy=(0.94, 0.84), xytext=(0.94, 0.94),
                xycoords="axes fraction", textcoords="axes fraction",
                ha="center", va="bottom", color="white", fontsize=9,
                path_effects=outline, arrowprops={"arrowstyle": "<-", "color": "white",
                                                "path_effects": outline})
    ax.set(xlim=(left, right), ylim=(bottom, top), xticks=[], yticks=[], aspect="equal")


def figure_caption(fig, text):
    """Place a wrapped provenance note below the figure panels."""
    width = int(fig.get_figwidth() * 14)
    caption = "\n".join(fill(paragraph, width=width) for paragraph in text.splitlines())
    fig.text(0.03, 0.023, caption, ha="left", va="bottom", fontsize=8, color="0.25")


def save_qc_figure(fig, folder, name, bottom=0.18):
    """Save the same QC layout in raster and vector form."""
    folder.mkdir(parents=True, exist_ok=True)
    fig.subplots_adjust(bottom=bottom, top=0.86)
    try:
        fig.savefig(folder / f"{name}.png", dpi=200)
        fig.savefig(folder / f"{name}.pdf")
    finally:
        plt.close(fig)
