"""Windows/Qt selector recovery and native API contract tests; no OCR/API calls."""

import ctypes
import unittest
from ctypes import wintypes
from types import SimpleNamespace
from unittest.mock import patch

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtWidgets import QApplication

from st import winapi
from st.region import RegionPicker, _ScreenSelector


class NativeCoordinatesTest(unittest.TestCase):
    def test_monitor_handle_uses_pointer_sized_type(self):
        self.assertEqual(ctypes.sizeof(winapi.user32.MonitorFromWindow.restype), ctypes.sizeof(ctypes.c_void_p))
        self.assertEqual(winapi.user32.GetMonitorInfoW.argtypes[0], wintypes.HMONITOR)

    def test_get_monitor_failure_raises(self):
        with patch.object(winapi.user32, "MonitorFromWindow", return_value=0x100000001), \
             patch.object(winapi.user32, "GetMonitorInfoW", return_value=0):
            with self.assertRaises(OSError):
                winapi.monitor_rect_of_window(123)

    def test_client_query_failure_raises(self):
        with patch.object(winapi.user32, "GetClientRect", return_value=0):
            with self.assertRaises(OSError):
                winapi.client_rect_on_screen(123)


class SelectorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = _ScreenSelector(self.app.primaryScreen())
        self.window.resize(400, 200)
        self.picked, self.failed = [], []
        self.window.picked.connect(self.picked.append)
        self.window.failed.connect(self.failed.append)

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()

    @staticmethod
    def event(x, y, button=Qt.MouseButton.LeftButton):
        return SimpleNamespace(position=lambda: QPointF(x, y), button=lambda: button)

    def test_drag_from_zero_not_lost_and_no_inclusive_qrect_pixel(self):
        self.window.mousePressEvent(self.event(0, 0))
        self.window.mouseMoveEvent(self.event(100, 80))
        self.assertEqual(self.window._end, QPointF(100, 80))
        with patch("st.region.client_rect_on_screen", return_value=(-500, 0, 0, 250)), \
             patch("st.region.monitor_rect_of_window", return_value=(-500, 0, 0, 250)), \
             patch.object(self.window, "devicePixelRatioF", return_value=1.25):
            self.window.mouseReleaseEvent(self.event(100, 80))
        self.assertEqual(self.picked, [(-500, 0, 125, 100)])

    def test_right_click_does_not_start_selection(self):
        self.window.mousePressEvent(self.event(10, 10, Qt.MouseButton.RightButton))
        self.window.mouseReleaseEvent(self.event(100, 80, Qt.MouseButton.RightButton))
        self.assertIsNone(self.window._start)
        self.assertEqual(self.picked, [])

    def test_failed_native_query_is_a_signal_not_unhandled_gui_exception(self):
        self.window.mousePressEvent(self.event(10, 10))
        with patch("st.region.client_rect_on_screen", side_effect=OSError("display disconnected")):
            self.window.mouseReleaseEvent(self.event(100, 80))
        self.assertEqual(self.failed, ["display disconnected"])
        self.assertEqual(self.picked, [])

    def test_picker_error_closes_selection_then_reports_error(self):
        picker = RegionPicker()
        picker._windows = [self.window]
        events = []
        picker.done.connect(lambda rect: events.append(("done", rect)))
        picker.failed.connect(lambda message: events.append(("failed", message)))
        picker._fail("bad monitor")
        self.assertEqual(events, [("done", None), ("failed", "bad monitor")])
        self.assertEqual(picker._windows, [])
        picker.close()


if __name__ == "__main__":
    unittest.main()
