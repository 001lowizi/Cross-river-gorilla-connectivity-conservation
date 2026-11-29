"""Small-grid checks of the target-only Sentinel-2 screening and radiometry."""

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from rasterio.crs import CRS
from rasterio.transform import from_origin
from rasterio.windows import Window

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cross_river_gorilla.sentinel2_target import aligned_window, decode_cog_band, matched_dates, target_masks


def test_native_window_rejects_shift_and_partial_coverage():
    source = SimpleNamespace(crs=CRS.from_epsg(32632), res=(20, 20), count=1, width=200, height=200,
                             transform=from_origin(0, 4_000, 20, 20))
    assert aligned_window(source, (20, 3_900, 80, 3_980), 20) == Window(1, 1, 3, 4)
    with pytest.raises(ValueError, match="not aligned"):
        aligned_window(source, (30, 3_900, 90, 3_980), 20)
    with pytest.raises(ValueError, match="not fully covered"):
        aligned_window(source, (-20, 3_900, 80, 3_980), 20)


def test_buffer_uses_cloud_in_read_halo_and_retains_native_shape():
    scl = np.full((16, 16), 4, dtype=np.uint8)
    scl[8, 2] = 9  # cloud lies outside the display crop; dilation still reaches inside
    centre, masks = target_masks(scl)
    assert centre.shape == (20, 20) and np.all(centre == 4)
    assert masks["primary"].all()
    assert not masks["buffered"][10, 0] and masks["buffered"][10, -1]


def test_shadows_and_missing_band_data_are_excluded():
    scl = np.full((16, 16), 4, dtype=np.uint8)
    scl[8, 8] = 3
    band = np.ones((32, 32), dtype=np.float32)
    band[7, 7] = np.nan
    centre, masks = target_masks(scl, {"B04": band})
    assert centre[10, 10] == 3 and not masks["primary"][10, 10]
    assert masks["primary"][10, 14] and not masks["buffered"][10, 14]
    assert not masks["primary"][1, 1]


def test_collection_one_scale_and_offset_are_applied_once():
    asset = {"raster:bands": [{"scale": 0.0001, "offset": -0.1, "nodata": 0}]}
    state = {"scale": 0.0001, "offset": -0.1, "nodata": 0}
    values = np.array([0, 900, 1300, 2300], dtype=np.uint16)
    np.testing.assert_allclose(decode_cog_band(values, asset, state), [np.nan, -0.01, 0.03, 0.13])
    with pytest.raises(ValueError, match="disagree"):
        decode_cog_band(values, asset, {**state, "offset": 0})


def test_season_matching_prefers_close_dates_without_using_ineligible_scenes():
    days = ("2020-01-05", "2020-01-15", "2020-01-20", "2020-02-04", "2020-02-19",
            "2024-01-04", "2024-01-15", "2024-01-19", "2024-02-03", "2024-02-18")
    rows = [{"date": day, "eligible": day != "2024-01-15", "local_buffered_fraction": 1.0} for day in days]
    assert matched_dates(rows) == {
        2020: ["2020-01-05", "2020-01-20", "2020-02-04", "2020-02-19"],
        2024: ["2024-01-04", "2024-01-19", "2024-02-03", "2024-02-18"],
    }
    assert matched_dates(rows[:-1]) is None
