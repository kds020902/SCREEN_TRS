"""Select inside any one monitor; convert its Qt-local drag to native client pixels for mss.

One selector per screen handles separate display origins/scales. Cross-monitor
drags are rejected rather than capturing the wrong area at mixed DPI settings.
"""

from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QGuiApplication, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from .coordinates import physical_drag_rect
from .winapi import client_rect_on_screen, monitor_rect_of_window


class _ScreenSelector(QWidget):
    picked = pyqtSignal(object)      # (x, y, w, h) physical, or None when cancelled
    failed = pyqtSignal(str)

    def __init__(self, screen):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setGeometry(screen.geometry())
        self._screen = screen
        self._start: QPointF | None = None
        self._end: QPointF | None = None
        # Give Qt the intended screen before showing a selector on mixed-DPI desktops.
        self.winId()
        self.windowHandle().setScreen(screen)
        self.setGeometry(screen.geometry())

    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0, 90))
        if self._start is not None and self._end is not None:
            r = QRectF(self._start, self._end).normalized()
            p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            p.fillRect(r, Qt.GlobalColor.transparent)
            p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            p.setPen(QPen(QColor(255, 210, 0), 2))
            p.drawRect(r)
        p.setPen(QColor(255, 255, 255))
        p.drawText(20, 30, "이 모니터 안에서 번역할 영역을 드래그하세요 · Esc 취소")

    def mousePressEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton:
            return
        self._start = self._end = e.position()
        self.update()

    def mouseMoveEvent(self, e):
        if self._start is not None:
            self._end = e.position()
            self.update()

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton or self._start is None:
            return
        r = QRectF(self._start, e.position()).normalized()
        if r.width() < 8 or r.height() < 8:
            self.picked.emit(None)
            return
        try:
            handle = int(self.winId())
            rect = physical_drag_rect(
                (self._start.x(), self._start.y()), (e.position().x(), e.position().y()),
                (self.width(), self.height()), client_rect_on_screen(handle),
                scale=self.devicePixelRatioF(), clip_bounds=monitor_rect_of_window(handle),
            )
        except (OSError, ValueError) as exc:
            self.failed.emit(str(exc))
            return
        self.picked.emit(rect)

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self.picked.emit(None)


class RegionPicker(QWidget):
    """Shows a selector on every screen; emits done((x, y, w, h)) or done(None)."""
    done = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._windows: list[_ScreenSelector] = []

    def start(self):
        self._close_selectors()
        for screen in QGuiApplication.screens():
            w = _ScreenSelector(screen)
            w.picked.connect(self._finish)
            w.failed.connect(self._fail)
            w.show()
            w.activateWindow()
            self._windows.append(w)

    def _close_selectors(self):
        for w in self._windows:
            w.close()
            w.deleteLater()
        self._windows = []

    def _finish(self, rect):
        self._close_selectors()
        self.done.emit(rect)

    def _fail(self, message):
        self._finish(None)
        self.failed.emit(message)
