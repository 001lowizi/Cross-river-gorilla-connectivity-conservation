"""Cartographic conventions shared by the Sentinel-2 and JRC manuscript figures."""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cross_river_gorilla.sentinel2_target_maps import (
    MARKER_LABELS, TMF_PALETTE, add_locator, marker_handles,
)
from cross_river_gorilla.tmf_maps import ATTRIBUTION, CONDITION


def test_forest_class_hues_agree_across_figure_modules():
    assert list(TMF_PALETTE) == [1, 2, 3, 4, 5, 6]
    # Regrowth, water and other land cover use identical hues in both modules;
    # the overlay lightens the three forest/deforestation tones for transparency.
    for overlay_code, landscape_index in ((4, 3), (5, 4), (6, 5)):
        assert TMF_PALETTE[overlay_code][0] == CONDITION[landscape_index][0]
    for overlay_code in (1, 2, 3):
        assert TMF_PALETTE[overlay_code][0] != CONDITION[overlay_code - 1][0]


def test_landscape_map_attribution_reports_grid_and_sources():
    assert "EPSG:4326" in ATTRIBUTION
    assert "TMF v1.2025" in ATTRIBUTION and "UNEP-WCMC / IUCN" in ATTRIBUTION


def test_candidate_marker_legend_matches_the_drawn_symbols():
    handles = marker_handles()
    assert [handle.get_label() for handle in handles] == list(MARKER_LABELS.values())
    assert all(handle.get_marker() in ("+", "x") for handle in handles)


def test_missing_boundary_inputs_leave_the_composite_layout_unchanged():
    fig = plt.figure(figsize=(6, 4))
    try:
        assert add_locator(fig, None) is False
        assert not fig.axes
    finally:
        plt.close(fig)


def test_locator_draws_nigeria_and_afi_window_panels():
    locator = {"nigeria": box(2, 4, 14, 14), "envelope": box(8, 5, 10, 7),
               "sites": {"Afi River": box(8.4, 5.4, 8.8, 5.8), "Mbe Mountains": box(9, 5.4, 9.4, 5.8)},
               "window": (8.5, 5.5, 8.6, 5.6)}
    fig = plt.figure(figsize=(11, 10.4))
    try:
        assert add_locator(fig, locator) is True
        assert len(fig.axes) == 2
        titles = [ax.get_title() for ax in fig.axes]
        assert titles == ["Nigeria", "Afi River FR"]
    finally:
        plt.close(fig)
