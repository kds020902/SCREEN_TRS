"""No GPU, OCR weights, API key, or desktop layout changes are needed."""

import math
import unittest

from st.coordinates import physical_drag_rect


class CoordinatesTest(unittest.TestCase):
    def test_scaling_and_negative_monitor_origins(self):
        for scale in (1.0, 1.25, 1.5, 2.0):
            for origin in ((0, 0), (-2560, 0), (1920, -1440)):
                with self.subTest(scale=scale, origin=origin):
                    x, y = origin
                    native = (x, y, x + int(1600 * scale), y + int(960 * scale))
                    expected = (x + int(100 * scale), y + int(80 * scale), int(200 * scale), int(120 * scale))
                    self.assertEqual(physical_drag_rect((100, 80), (300, 200), (1600, 960), native), expected)

    def test_reverse_drag_same_pixels(self):
        args = ((1600, 960), (-2000, -1200, 0, 0))
        self.assertEqual(physical_drag_rect((300, 200), (100, 80), *args),
                         physical_drag_rect((100, 80), (300, 200), *args))

    def test_zero_origin_is_a_valid_start(self):
        self.assertEqual(physical_drag_rect((0, 0), (100, 80), (1600, 960), (-2000, 0, 0, 1200)),
                         (-2000, 0, 125, 100))

    def test_fractional_endpoints_round_outward(self):
        self.assertEqual(physical_drag_rect((.5, 1.5), (100.5, 81.5), (1600, 960), (0, 0, 2000, 1200)),
                         (0, 1, 126, 101))

    def test_actual_client_extent_overrides_rounded_qt_size(self):
        self.assertEqual(physical_drag_rect((0, 0), (1707, 960), (1707, 960), (-2560, 0, 0, 1440)),
                         (-2560, 0, 2560, 1440))

    def test_rounded_qt_screen_width_does_not_distort_interior_scale(self):
        # 2560 physical pixels / 1.5 rounds to 1707 logical screen pixels.
        self.assertEqual(physical_drag_rect((100, 80), (300, 200), (1707, 960), (-2560, 0, 0, 1440), scale=1.5),
                         (-2410, 120, 300, 180))

    def test_last_rounded_pixel_is_clipped_to_monitor(self):
        self.assertEqual(physical_drag_rect((0, 0), (1707, 960), (1707, 960), (-2560, 0, 1, 1440),
                                           scale=1.5, clip_bounds=(-2560, 0, 0, 1440)),
                         (-2560, 0, 2560, 1440))

    def test_cross_monitor_or_outside_drag_is_rejected(self):
        for end in ((1601, 100), (-1, 100), (100, 961), (100, -1)):
            with self.subTest(end=end), self.assertRaises(ValueError):
                physical_drag_rect((10, 10), end, (1600, 960), (0, 0, 2000, 1200))

    def test_invalid_geometry_is_rejected(self):
        for start, end, size, bounds in (
            ((10, 10), (10, 20), (100, 100), (0, 0, 100, 100)),
            ((10, 10), (20, 10), (100, 100), (0, 0, 100, 100)),
            ((10, 10), (20, 20), (0, 100), (0, 0, 100, 100)),
            ((10, 10), (20, 20), (100, 100), (0, 0, 0, 100)),
            ((math.nan, 10), (20, 20), (100, 100), (0, 0, 100, 100)),
        ):
            with self.subTest(start=start, end=end, size=size), self.assertRaises(ValueError):
                physical_drag_rect(start, end, size, bounds)


if __name__ == "__main__":
    unittest.main()
