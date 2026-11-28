"""Known grid checks for paired validity, patch edges and shared components."""

import sys
from pathlib import Path

import numpy as np
import pytest
from rasterio.transform import from_origin

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cross_river_gorilla.change_detection import MISSING, classify_events
from cross_river_gorilla.connectivity import pairwise_connectivity
from cross_river_gorilla.fragmentation import measure_patches, patch_metrics
from cross_river_gorilla.tmf_analysis import Grid, block_sums, histogram


def test_annual_transition_rules_exclude_undefined():
    start = np.array([[1, 2, 4, 3, 6, 1, 0, 5, 5, 1]])
    end = np.array([[2, 3, 3, 4, 4, 1, 4, 6, 0, 2]])
    valid = np.ones(start.shape, dtype=bool)
    valid[0, -1] = False
    np.testing.assert_array_equal(classify_events(start, end, valid),
                                  [[1, 2, 2, 3, 4, 0, MISSING, 5, MISSING, MISSING]])


def test_geodesic_histogram_has_different_weights_and_excludes_missing():
    grid = Grid((2, 2), from_origin(8, 64, 1, 1))
    areas = grid.cell_areas()
    assert areas[0, 0] < areas[1, 0]
    codes = np.array([[1, 0], [2, 0]])
    counts, weights = histogram(codes, areas, codes > 0, 7)
    np.testing.assert_array_equal(counts, [0, 1, 1, 0, 0, 0, 0])
    np.testing.assert_allclose(weights[[1, 2]], areas[:, 0])


def test_block_votes_preserve_partial_blocks_at_window_edges():
    np.testing.assert_array_equal(block_sums(np.ones((5, 4), dtype=bool), 3), [[9, 3], [6, 2]])


def test_internal_edge_uses_correct_faces_and_skips_unknown_cells():
    forest = np.array([[1, 0], [0, 0]], dtype=bool)
    areas = np.full((2, 2), 100.0)
    faces = [np.array([50., 40., 30.]), np.array([10., 20.])]
    patches = measure_patches(forest, np.ones_like(forest), areas, faces, 4)
    np.testing.assert_array_equal(patches.edge_m, [0., 50.])
    metrics = patch_metrics(patches, areas.sum(), patches.retained(0))
    assert metrics["n_patches"] == 1
    assert metrics["edge_density_m_per_valid_ha"] == pytest.approx(50. / 0.04)
    assert metrics["effective_mesh_ha"] == pytest.approx(0.01 ** 2 / 0.04)
    valid = np.array([[1, 0], [1, 1]], dtype=bool)
    masked = measure_patches(forest, valid, areas, faces, 4)
    np.testing.assert_array_equal(masked.edge_m, [0., 40.])


def test_shared_patch_depends_on_adjacency_and_size():
    forest = np.eye(2, dtype=bool)
    valid = np.ones_like(forest)
    areas = np.full((2, 2), 3_000.)
    faces = [np.ones(3), np.ones(2)]
    sites = {"west": np.array([[1, 0], [0, 0]], dtype=bool),
             "east": np.array([[0, 0], [0, 1]], dtype=bool)}
    side = measure_patches(forest, valid, areas, faces, 4)
    corner = measure_patches(forest, valid, areas, faces, 8)
    assert not next(pairwise_connectivity(side, side.retained(0), sites, areas))["shares_continuous_patch"]
    pair = next(pairwise_connectivity(corner, corner.retained(0.5), sites, areas))
    assert pair["shares_continuous_patch"]
    assert pair["full_area_of_shared_patches_ha"] == pytest.approx(0.6)
    assert not next(pairwise_connectivity(corner, corner.retained(1), sites, areas))["shares_continuous_patch"]
