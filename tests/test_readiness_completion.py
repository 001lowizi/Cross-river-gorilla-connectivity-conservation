"""Offline tests for same-date northern-footprint supplementation."""

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cross_river_gorilla.pilot_completion import (
    RecoveryTileReads, complete_same_date_records, merge_primary_fallback, temporal_support,
)


def record(value, primary, strict, buffered):
    primary = np.array([primary], dtype=bool)
    return {"bands": {b: np.where(primary, value + i, np.nan).astype(np.float32)
                      for i, b in enumerate(["B02", "B08"])},
            "masks": {"primary": primary, "strict": np.array([strict], dtype=bool),
                      "buffered": np.array([buffered], dtype=bool)},
            "inside": np.ones_like(primary), "cross_tile_diff": {}}


class ReadinessCompletionTests(unittest.TestCase):
    def test_recovery_reuses_and_closes_shared_source(self):
        source = MagicMock()
        dataset = source.__enter__.return_value
        href = "https://example.invalid/tile/B02.tif"
        with patch("cross_river_gorilla.pilot_completion.rasterio.open", return_value=source) as acquire:
            with RecoveryTileReads(lambda url: url, {}) as reads:
                self.assertIs(reads.raster(href), dataset)
                self.assertIs(reads.raster(href), dataset)
                acquire.assert_called_once_with(href)
            source.__exit__.assert_called_once()

    def test_recovery_does_not_repeat_failed_shared_metadata_request(self):
        href = "https://example.invalid/tile/metadata.xml"
        with patch("cross_river_gorilla.pilot_completion.read_product_metadata",
                   side_effect=requests.ConnectionError) as acquire:
            with RecoveryTileReads(lambda url: url, {}) as reads:
                for _ in range(2):
                    with self.assertRaises(requests.ConnectionError):
                        reads.metadata(href, fresh=True)
            self.assertEqual(acquire.call_count, 1)

    def test_fills_holes_not_duplicate_good_pixels(self):
        base = record(.1, [True, False], [True, False], [True, False])
        extra = record(.2, [True, True], [True, True], [True, True])
        result, added = merge_primary_fallback(base, extra, ["B02", "B08"])
        self.assertEqual(added, 1)
        np.testing.assert_allclose(result["bands"]["B02"], [[.1, .2]])
        np.testing.assert_allclose(result["bands"]["B08"], [[1.1, 1.2]])
        self.assertTrue(result["masks"]["primary"].all())
        self.assertTrue(np.isnan(base["bands"]["B02"][0, 1]))

    def test_sensitivity_restricts_same_selected_source(self):
        base = record(.1, [True, False], [False, False], [False, False])
        extra = record(.2, [True, True], [True, False], [True, False])
        result, _ = merge_primary_fallback(base, extra, ["B02", "B08"])
        self.assertFalse(result["masks"]["strict"].any())
        self.assertFalse(result["masks"]["buffered"].any())

    def test_supplement_alone_is_one_record(self):
        extra = record(.2, [True, False], [True, False], [True, False])
        result, added = merge_primary_fallback(None, extra, ["B02", "B08"])
        self.assertEqual(added, 1)
        np.testing.assert_array_equal(result["masks"]["primary"], [[True, False]])

    def test_misaligned_supplement_fails(self):
        base = record(.1, [True, False], [True, False], [True, False])
        extra = record(.2, [True], [True], [True])
        with self.assertRaises(ValueError):
            merge_primary_fallback(base, extra, ["B02", "B08"])

    def test_different_envelope_mask_fails(self):
        base = record(.1, [True, False], [True, False], [True, False])
        extra = record(.2, [True, False], [True, False], [True, False])
        extra["inside"][0, 1] = False
        with self.assertRaises(ValueError):
            merge_primary_fallback(base, extra, ["B02", "B08"])

    def test_incomplete_accepted_vector_fails(self):
        extra = record(.2, [True, False], [True, False], [True, False])
        extra["bands"]["B08"][0, 0] = np.nan
        with self.assertRaises(ValueError):
            merge_primary_fallback(None, extra, ["B02", "B08"])

    def test_fallback_sensitivity_cannot_add_primary_rejections(self):
        extra = record(.2, [True, False], [True, True], [True, False])
        with self.assertRaises(ValueError):
            merge_primary_fallback(None, extra, ["B02", "B08"])

    def test_outside_envelope_acceptance_fails(self):
        extra = record(.2, [True, False], [True, False], [True, False])
        extra["inside"][0, 0] = False
        with self.assertRaises(ValueError):
            merge_primary_fallback(None, extra, ["B02", "B08"])

    def complete_fixture(self, data, extra, meta, rows):
        settings = {"bands": {"reflectance_10m": ["B02", "B08"], "reflectance_20m": []},
                    "footprint_completion": {"aoi_extra_tiles": {"afi": ["north"]}}}
        with patch("cross_river_gorilla.pilot_completion.supplemental_record", return_value=(extra, meta, True)):
            return complete_same_date_records(
                data, rows, ["2024-01-01"], settings, {"afi": (0, 0, 20, 10)},
                {"afi": np.ones((1, 2), dtype=bool)},
                {"afi": np.array([[True, False]])}, Path("unused-cache"), None, None, None, {})

    def test_completion_updates_same_date_statistics_and_separates_footprint(self):
        base = record(.1, [True, False], [True, False], [True, False])
        extra = record(.2, [True, True], [True, True], [True, True])
        data, rows = {"afi": {"2024-01-01": base}}, [{"aoi": "afi", "date": "2024-01-01", "tiles": "south", "scene_cloud_pct": 10}]
        meta = {"status": "ok", "source": {"item_id": "synthetic", "scene_cloud_pct": 20},
                "scl_class_counts_inside": {"4": 2}, "asset_headers": {"SCL": {"bounds": [0, 0, 20, 10]}}}
        output = self.complete_fixture(data, extra, meta, rows)
        self.assertEqual(len(data["afi"]), 1)
        self.assertEqual(rows[0]["clear_primary"], 1)
        self.assertEqual(rows[0]["primary_observations_added"], 1)
        self.assertEqual(rows[0]["added_outside_base_raster_footprint"], 1)
        self.assertEqual(rows[0]["added_within_base_raster_footprint"], 0)
        self.assertEqual(output["tile_bounds"]["north"], [0, 0, 20, 10])
        self.assertTrue(np.isnan(base["bands"]["B02"][0, 1]))

    def test_failed_supplement_preserves_base_and_failure_not_cloud(self):
        base = record(.1, [True, False], [True, False], [True, False])
        data, rows = {"afi": {"2024-01-01": base}}, [{"aoi": "afi", "date": "2024-01-01", "tiles": "south"}]
        output = self.complete_fixture(data, None, {"status": "read_failed", "error_type": "HTTPError"}, rows)
        self.assertEqual(rows[0]["clear_primary"], .5)
        self.assertEqual(rows[0]["primary_observations_added"], 0)
        self.assertEqual(output["failures"][0]["error_type"], "HTTPError")
        self.assertIs(data["afi"]["2024-01-01"], base)

    def test_temporal_support_uses_pixel_acceptance_not_record_dates_alone(self):
        dates = ["2023-11-05", "2023-12-05", "2024-01-05", "2024-02-05"]
        records = [record(.1, mask, mask, mask) for mask in
                   ([True, False], [True, False], [True, False], [False, True])]
        result = temporal_support(dates, records, np.ones((1, 2), dtype=bool))
        self.assertEqual(result["pixels_ge_minimum_observations"], 1)
        self.assertEqual(result["median_usable_date_span_days_for_screened_pixels"], 61)
        self.assertEqual(result["pct_inside_with_three_or_more_observed_months"], 50)
        self.assertEqual(result["first_usable_acquisition_date"], dates[0])

    def test_temporal_support_all_missing_is_not_full_date_span(self):
        empty = record(.1, [False, False], [False, False], [False, False])
        result = temporal_support(["2024-01-01"], [empty], np.ones((1, 2), dtype=bool))
        self.assertIsNone(result["median_usable_date_span_days_for_screened_pixels"])
        self.assertIsNone(result["first_usable_acquisition_date"])
        self.assertEqual(result["sampled_dates_with_any_usable_in_envelope_pixel"], 0)

    def test_temporal_support_rejects_duplicate_dates(self):
        sample = record(.1, [True, True], [True, True], [True, True])
        with self.assertRaises(ValueError):
            temporal_support(["2024-01-01", "2024-01-01"], [sample, sample], np.ones((1, 2), dtype=bool))

    def test_temporal_support_excludes_outside_envelope_denominator(self):
        mask = [True, False]
        sample = record(.1, mask, mask, mask)
        result = temporal_support(["2024-01-01", "2024-02-01", "2024-02-11"],
                                  [sample] * 3, np.array([[True, False]]))
        self.assertEqual(result["pct_inside_with_two_or_more_observed_months"], 100)
        self.assertEqual(result["pixels_ge_minimum_observations"], 1)


if __name__ == "__main__":
    unittest.main()
