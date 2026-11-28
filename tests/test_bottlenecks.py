"""Known-width bridges, site contacts and boundary effects on a small raster."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.ndimage import binary_erosion

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cross_river_gorilla.bottlenecks import limiting_route, square_width, width_persistence


PAIR = ("west", "east")


def bridge(strip_width):
    grid = np.zeros((17, 27), dtype=np.uint8)
    grid[2:15, 1:10] = 1
    grid[2:15, 17:26] = 1
    grid[6:6 + strip_width, 10:17] = 2
    sites = {name: np.zeros(grid.shape, dtype=bool) for name in PAIR}
    sites["west"][:, :8] = True
    sites["east"][:, 19:] = True
    return grid, sites


@pytest.mark.parametrize(("strip_width", "expected"), [(1, 1), (2, 1), (3, 3), (4, 3), (5, 5), (6, 5)])
def test_exact_width_of_axis_aligned_bridge(strip_width, expected):
    grid, sites = bridge(strip_width)
    modes, limits = width_persistence(square_width(grid > 0), sites, (1, 7))
    assert modes[1].connected[PAIR]
    assert not modes[7].connected[PAIR]
    assert limits[PAIR] == expected


def test_square_width_matches_erosion_at_interior_holes_and_array_edges():
    forest = np.ones((8, 10), dtype=bool)
    forest[3, 4] = False
    widths = square_width(forest)
    for side in (1, 3, 5, 7):
        expected = binary_erosion(forest, structure=np.ones((side, side), dtype=bool), border_value=0)
        np.testing.assert_array_equal(widths >= side, expected)


def test_only_broad_forest_crosses_the_degraded_strip():
    grid, sites = bridge(5)
    strict, strict_limits = width_persistence(square_width(grid == 1), sites, (1, 5))
    broad, broad_limits = width_persistence(square_width(grid > 0), sites, (1, 5))
    assert not strict[1].connected[PAIR] and strict_limits[PAIR] == 0
    assert broad[5].connected[PAIR] and broad_limits[PAIR] == 5


def test_widest_route_locates_a_limiting_run_between_stronger_components():
    grid, sites = bridge(5)
    widths = square_width(grid > 0)
    route = limiting_route(widths, sites["west"], sites["east"], 5)
    assert route.wider_contact_a and route.wider_contact_b
    assert sites["west"][tuple(route.cells[0])] and sites["east"][tuple(route.cells[-1])]
    assert (np.abs(np.diff(route.cells, axis=0)).sum(axis=1) == 1).all()
    assert len(route.sections) == 1
    kind, cells = route.sections[0]
    assert kind == "between wider components"
    assert (widths[tuple(cells.T)] == 5).all()
    assert set(range(10, 17)) <= set(cells[:, 1])


def test_widest_route_uses_the_wider_bridge_when_a_narrow_shortcut_exists():
    grid, sites = bridge(1)
    grid[9:14, 10:17] = 2
    sites["west"][7:, :] = False
    sites["east"][7:, :] = False
    widths = square_width(grid > 0)
    _, limits = width_persistence(widths, sites, (1, 3, 7))
    assert limits[PAIR] == 5
    route = limiting_route(widths, sites["west"], sites["east"], limits[PAIR])
    bridge_rows = route.cells[(route.cells[:, 1] >= 10) & (route.cells[:, 1] < 17), 0]
    np.testing.assert_array_equal(bridge_rows, np.full(7, 11))


def test_site_contact_limit_is_not_reported_as_an_interior_bottleneck():
    forest = np.ones((9, 13), dtype=bool)
    widths = square_width(forest)
    sites = {"west": np.zeros(forest.shape, dtype=bool), "east": np.zeros(forest.shape, dtype=bool)}
    sites["west"][0, 0:4] = True
    sites["east"][3:6, 9:11] = True
    states, limits = width_persistence(widths, sites, (1, 3, 5))
    assert limits[PAIR] == 1
    assert states[3].contacts == {"west": 0, "east": 6}
    route = limiting_route(widths, sites["west"], sites["east"], limits[PAIR])
    assert not route.wider_contact_a and route.wider_contact_b
    assert route.sections[0][0] == "site contact"


def test_diagonal_contact_cannot_connect_two_sites():
    forest = np.eye(2, dtype=bool)
    west = np.array([[True, False], [False, False]])
    east = np.array([[False, False], [False, True]])
    _, limits = width_persistence(square_width(forest), {"west": west, "east": east}, (1,))
    assert limits[PAIR] == 0


def test_outside_forest_can_relieve_edge_clearance_but_not_complete_a_route():
    observed = np.ones((9, 15), dtype=bool)
    core = (slice(3, 6), slice(3, 12))
    valid = np.ones((3, 9), dtype=bool)
    sites = {"west": np.zeros_like(valid), "east": np.zeros_like(valid)}
    sites["west"][1, 0] = True
    sites["east"][1, -1] = True
    with_context = square_width(observed)[core]
    clipped, _ = width_persistence(square_width(valid), sites, (1, 5))
    halo, _ = width_persistence(np.where(valid, with_context, 0), sites, (1, 5))
    assert not clipped[5].connected[PAIR] and halo[5].connected[PAIR]
    valid[:, 4] = False
    blocked, _ = width_persistence(np.where(valid, with_context, 0), sites, (1, 5))
    assert not blocked[1].connected[PAIR]
