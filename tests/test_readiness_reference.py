"""Regression checks for native counts and display-only reference alignment."""

import sys
import unittest
from pathlib import Path

import numpy as np
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cross_river_gorilla.reference import DISPLAY_NODATA, class_counts, display_crop, read_native_crop


class ReferenceWindowTests(unittest.TestCase):
    def test_native_counts_keep_zero_and_display_uses_different_support(self):
        crs = "EPSG:32632"
        bounds = (0, 0, 40, 40)
        with MemoryFile() as memory:
            with memory.open(driver="GTiff", count=1, height=2, width=2, dtype="uint8", crs=crs,
                             transform=from_origin(0, 40, 20, 20)) as source:
                source.write(np.array([[0, 25], [75, 100]], dtype=np.uint8), 1)
                crop = read_native_crop(source, bounds, box(0, 0, 20, 40), crs)

        land = np.array([[True, False], [True, True]])
        self.assertEqual(class_counts(crop.values[crop.inside & land]), {0: 1, 75: 1})
        inside = np.ones((4, 4), dtype=bool)
        inside[:, 2:] = False
        aligned = display_crop(crop, land, from_origin(0, 40, 10, 10), crs, inside)
        self.assertEqual(class_counts(aligned[inside]), {0: 4, 75: 4})
        self.assertTrue(np.all(aligned[~inside] == DISPLAY_NODATA))

    def test_source_extent_clips_window(self):
        crs = "EPSG:32632"
        with MemoryFile() as memory:
            with memory.open(driver="GTiff", count=1, height=2, width=2, dtype="uint8", crs=crs,
                             transform=from_origin(0, 40, 20, 20)) as source:
                source.write(np.ones((2, 2), dtype=np.uint8), 1)
                bounds = (20, 0, 60, 40)
                crop = read_native_crop(source, bounds, box(*bounds), crs)
                self.assertEqual(crop.values.shape, (2, 1))
                self.assertIsNone(read_native_crop(source, (40, 0, 80, 40), box(40, 0, 80, 40), crs))
