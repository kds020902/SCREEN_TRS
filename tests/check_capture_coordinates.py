"""Interactive-desktop check: capture only our own solid-colour test rectangle.

Run in a separate process with QT_SCALE_FACTOR=1, 1.25, or 1.5. This simulates
Qt scaling without changing Windows display settings; it is not a mixed-DPI
multi-monitor hardware test. No screenshots are saved or sent anywhere.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PyQt6.QtCore import QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QApplication, QWidget

from st.coordinates import physical_drag_rect
from st.engines import grab
from st.winapi import client_rect_on_screen, monitor_rect_of_window


class CalibrationWindow(QWidget):
    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("white"))
        p.fillRect(QRectF(32, 24, 96, 64), QColor(17, 83, 191))


def main():
    app = QApplication([])
    window = CalibrationWindow(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
    screen = app.primaryScreen()
    area = screen.availableGeometry()
    window.setGeometry(area.x() + 160, area.y() + 120, 320, 180)
    window.show()

    def verify():
        try:
            native = client_rect_on_screen(int(window.winId()))
            rect = physical_drag_rect((32, 24), (128, 88), (window.width(), window.height()), native,
                                      scale=window.devicePixelRatioF(), clip_bounds=monitor_rect_of_window(int(window.winId())))
            image = grab(rect)
            extrema = image.getextrema()
            assert extrema == ((17, 17), (83, 83), (191, 191)), extrema
            print(json.dumps({"qt_scale": window.devicePixelRatioF(), "native_client": native,
                              "capture": rect, "pixel_extrema": extrema, "matched": True}), flush=True)
            code = 0
        except Exception as exc:
            print(f"FAILED: {type(exc).__name__}: {exc}", flush=True)
            code = 1
        window.close()
        app.exit(code)

    QTimer.singleShot(400, verify)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
