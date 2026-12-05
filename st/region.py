"""Drag a rectangle on any monitor. Returns the rectangle in physical pixels (what mss captures), whatever the Windows
display scaling: one selector window per screen, its own monitor's physical origin + local position x device pixel ratio."""

from __future__ import annotations

from PyQt6.QtCore import QPoint, QRect, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QGuiApplication, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from .winapi import monitor_rect_of_window


class _ScreenSelector(QWidget):
    picked = pyqtSignal(object)      # (x, y, w, h) physical, or None when cancelled

    def __init__(self, screen):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setGeometry(screen.geometry())
        self._screen = screen
        self._start: QPoint | None = None
        self._end: QPoint | None = None

    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0, 90))
        if self._start and self._end:
            r = QRect(self._start, self._end).normalized()
            p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            p.fillRect(r, Qt.GlobalColor.transparent)
            p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            p.setPen(QPen(QColor(255, 210, 0), 2))
            p.drawRect(r)
        p.setPen(QColor(255, 255, 255))
        p.drawText(20, 30, "번역할 영역을 드래그하세요 · Esc 취소")

    def mousePressEvent(self, e):
        self._start = self._end = e.position().toPoint()
        self.update()

    def mouseMoveEvent(self, e):
        if self._start:
            self._end = e.position().toPoint()
            self.update()

    def mouseReleaseEvent(self, e):
        if not self._start:
            return
        r = QRect(self._start, e.position().toPoint()).normalized()
        if r.width() < 8 or r.height() < 8:
            self.picked.emit(None)
            return
        left, top, _, _ = monitor_rect_of_window(int(self.winId()))
        dpr = self._screen.devicePixelRatio()
        self.picked.emit((int(left + r.x() * dpr), int(top + r.y() * dpr), int(r.width() * dpr), int(r.height() * dpr)))

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self.picked.emit(None)


class RegionPicker(QWidget):
    """Shows a selector on every screen; emits done((x, y, w, h)) or done(None)."""
    done = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        self._windows: list[_ScreenSelector] = []

    def start(self):
        self._windows = []
        for screen in QGuiApplication.screens():
            w = _ScreenSelector(screen)
            w.picked.connect(self._finish)
            w.show()
            w.activateWindow()
            self._windows.append(w)

    def _finish(self, rect):
        for w in self._windows:
            w.close()
        self._windows = []
        self.done.emit(rect)
