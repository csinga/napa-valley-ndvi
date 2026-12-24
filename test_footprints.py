"""Check renderer selection rules without requiring GDAL or a download."""
import io
import struct
import unittest

from reconstruction.footprints import ORIGIN, WEST, SOUTH, exclusion, write_ring


class TestFootprints(unittest.TestCase):
    def test_threshold_and_boundary(self):
        box = (WEST - 3, WEST, SOUTH, SOUTH + 3)
        self.assertIsNone(exclusion(9, box, 4))
        self.assertEqual(exclusion(8.99, box, 4), "below_minimum_area")
        self.assertEqual(exclusion(10, box, 2), "short_exterior_ring")

    def test_outside(self):
        box = (WEST - 4, WEST - 1, SOUTH, SOUTH + 3)
        self.assertEqual(exclusion(9, box, 4), "outside_model_bounds")

    def test_local_coordinates(self):
        stream = io.BytesIO()
        x, y = ORIGIN
        points = [(x, y), (x + 8, y), (x, y + 3)]
        write_ring(stream, 12, (x, x + 8, y, y + 3), points)
        self.assertEqual(struct.unpack("<i8f", stream.getvalue()),
                         (3, 12, 8, 0, 0, 8, 0, 0, 3))


if __name__ == "__main__":
    unittest.main()
