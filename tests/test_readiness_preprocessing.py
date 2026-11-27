"""Offline regression tests: run with `python -m unittest discover -s tests`."""

import sys
import importlib.util
import unittest
from pathlib import Path

import numpy as np
from rasterio.io import MemoryFile
from rasterio.transform import from_origin

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cross_river_gorilla.preprocessing import (
    decode_reflectance, masked_median, nearest_upsample, parse_radiometry,
    qa_masks, select_clear_tiles,
)

spec = importlib.util.spec_from_file_location("reflectance_pilot", Path(__file__).resolve().parents[1]
                                            / "notebooks/03_reflectance_compositing_pilot.py")
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)


class ReadinessPreprocessingTests(unittest.TestCase):
    def test_old_baseline_zero_offset(self):
        xml = "<Product><BOA_QUANTIFICATION_VALUE unit='none'>10000</BOA_QUANTIFICATION_VALUE></Product>"
        meta = parse_radiometry(xml, ["B02", "B11"], "02.12")
        self.assertEqual(meta["offsets"], {"B02": 0, "B11": 0})

    def test_new_baseline_reads_actual_offsets(self):
        xml = ("<Product><BOA_QUANTIFICATION_VALUE>10000</BOA_QUANTIFICATION_VALUE>"
               "<BOA_ADD_OFFSET band_id='1'>-1000</BOA_ADD_OFFSET>"
               "<BOA_ADD_OFFSET band_id='11'>-900</BOA_ADD_OFFSET></Product>")
        self.assertEqual(parse_radiometry(xml, ["B02", "B11"], "05.11")["offsets"]["B11"], -900)

    def test_missing_modern_offsets_fails(self):
        with self.assertRaises(ValueError):
            parse_radiometry("<P><BOA_QUANTIFICATION_VALUE>10000</BOA_QUANTIFICATION_VALUE></P>",
                             ["B02"], "04.00")

    def test_nodata_not_negative_reflectance(self):
        values = decode_reflectance(np.array([0, 900, 1200], np.uint16), 10000, -1000)
        self.assertTrue(np.isnan(values[0]))
        np.testing.assert_allclose(values[1:], [-0.01, 0.02])

    def test_upsampling_does_not_create_detail(self):
        coarse = np.array([[4, 9], [3, 5]], np.uint8)
        fine = nearest_upsample(coarse)
        self.assertEqual(fine.shape, (4, 4))
        np.testing.assert_array_equal(fine[:2, :2], np.full((2, 2), 4))

    def test_cloud_mask_and_missing_swir(self):
        scl = np.array([[4, 9, 7, 4]], np.uint8)
        bands = {"B04": np.full((1, 4), 0.05), "B11": np.full((1, 4), 0.1)}
        bands["B11"][0, 3] = np.nan
        masks = qa_masks(scl, bands, [0, 1, 3, 8, 9, 10], [4, 5, 6, 11], 0, 10)
        np.testing.assert_array_equal(masks["primary"], [[True, False, True, False]])
        np.testing.assert_array_equal(masks["strict"], [[True, False, False, False]])

    def test_cloud_buffer_reduces_not_increases_acceptance(self):
        scl = np.full((9, 9), 4, np.uint8)
        scl[4, 4] = 9
        masks = qa_masks(scl, {"B04": np.ones((9, 9))}, [9], [4], 20, 10)
        self.assertLess(masks["buffered"].sum(), masks["primary"].sum())
        self.assertFalse(masks["buffered"][4, 5])

    def test_overlap_uses_clear_tile_once(self):
        west = {"scl": np.array([[9, 4]], np.uint8),
                "bands": {"B04": np.array([[0.9, 0.05]], np.float32)}}
        east = {"scl": np.array([[4, 4]], np.uint8),
                "bands": {"B04": np.array([[0.06, 0.07]], np.float32)}}
        record = select_clear_tiles([west, east], ["B04"], [9], [4], 0, 10)
        np.testing.assert_allclose(record["bands"]["B04"], [[0.06, 0.05]])
        np.testing.assert_array_equal(record["source"], [[2, 1]])
        np.testing.assert_array_equal(masked_median([record])["n_obs"], [[1, 1]])

    def test_clouds_never_enter_the_median(self):
        records = []
        for value, clear in [(0.05, True), (0.9, False), (0.07, True)]:
            masks = {m: np.array([[clear]]) for m in ("primary", "strict", "buffered")}
            records.append({"bands": {"B04": np.array([[value]])}, "masks": masks})
        result = masked_median(records)
        np.testing.assert_allclose(result["bands"]["B04"], [[0.06]])
        self.assertEqual(result["n_obs"][0, 0], 2)

    def test_no_observations_stays_nodata(self):
        record = {"bands": {"B04": np.array([[0.9]])},
                  "masks": {m: np.array([[False]]) for m in ("primary", "strict", "buffered")}}
        result = masked_median([record])
        self.assertTrue(np.isnan(result["bands"]["B04"][0, 0]))
        self.assertEqual(result["n_obs"][0, 0], 0)

    def test_misaligned_bands_fail_loudly(self):
        with self.assertRaises(ValueError):
            qa_masks(np.zeros((4, 4)), {"B11": np.ones((2, 2))}, [0], [4], 0, 10)

    def test_crop_at_raster_edge_pads_only_missing_pixels(self):
        with MemoryFile() as mem:
            with mem.open(driver="GTiff", height=4, width=4, count=1, dtype="uint16",
                          crs="EPSG:32632", transform=from_origin(0, 40, 10, 10), nodata=0) as ds:
                ds.write(np.arange(1, 17, dtype="uint16").reshape(4, 4), 1)
                arr = pilot.read_crop(ds, (20, 0, 60, 40))
        self.assertEqual(arr.shape, (4, 4))
        np.testing.assert_array_equal(arr[:, :2], [[3, 4], [7, 8], [11, 12], [15, 16]])
        np.testing.assert_array_equal(arr[:, 2:], np.zeros((4, 2), np.uint16))

    def test_outside_crop_stays_nodata(self):
        with MemoryFile() as mem:
            with mem.open(driver="GTiff", height=4, width=4, count=1, dtype="uint16",
                          crs="EPSG:32632", transform=from_origin(0, 40, 10, 10)) as ds:
                ds.write(np.ones((4, 4), np.uint16), 1)
                arr = pilot.read_crop(ds, (60, 0, 100, 40))
        self.assertFalse(arr.any())

    def test_crop_alignment_is_checked_not_rounded(self):
        with self.assertRaises(ValueError):
            pilot._int_window(from_origin(0, 40, 20, 20), (10, 0, 50, 40))

    def test_even_date_selection_is_contiguous_and_not_cloud_ranked(self):
        import pandas as pd
        dates = ["2020-01-01", "2020-11-01", "2020-11-06", "2020-11-11", "2020-11-16",
                 "2020-11-21", "2020-11-26", "2020-12-01", "2021-01-01", "2021-02-01", "2021-03-01"]
        cat = pd.DataFrame({"date": dates, "cloud_cover": np.arange(len(dates))[::-1]})
        periods = {"season": {"start": "2020-11-01", "end": "2021-02-28"}}
        picked = pilot.sample_dates(cat, periods, 4)
        self.assertNotIn("2020-01-01", picked)
        self.assertNotIn("2021-03-01", picked)
        self.assertEqual([d for d in picked if d.startswith("2020-11")],
                         ["2020-11-01", "2020-11-11", "2020-11-16", "2020-11-26"])
        self.assertIn("2021-02-01", picked)

    def test_shared_endpoint_dates_are_not_acquired_twice(self):
        import pandas as pd
        cat = pd.DataFrame({"date": ["2023-11-01", "2024-01-01", "2024-02-01"] * 2})
        periods = {"season": {"start": "2023-11-01", "end": "2024-02-29"},
                   "endpoint": {"start": "2024-01-01", "end": "2024-02-29"}}
        self.assertEqual(pilot.sample_dates(cat, periods, 4),
                         ["2023-11-01", "2024-01-01", "2024-02-01"])


if __name__ == "__main__":
    unittest.main()
