"""The subtitle window: always on top, translucent, excluded from screen capture, click-through when locked."""

from __future__ import annotations

from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget

from .winapi import exclude_from_capture


class Overlay(QWidget):
    def __init__(self, settings):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.s = settings
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self._locked = False
        self._drag: QPoint | None = None
        self.history: list[tuple[str, str]] = []

        self.box = QWidget(self)
        lay = QVBoxLayout(self.box)
        lay.setContentsMargins(16, 10, 16, 12)
        self.original = QLabel("", self.box)
        self.translation = QLabel("영역을 지정하면 여기에 번역이 나와요", self.box)
        for lab in (self.original, self.translation):
            lab.setWordWrap(True)
            lab.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
            lay.addWidget(lab)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.box)
        self.apply_style()
        g = settings.overlay_geometry
        self.setGeometry(*(g if len(g) == 4 else (200, 800, 900, 140)))

    def apply_style(self):
        a = int(255 * self.s.opacity)
        self.box.setStyleSheet(f"background: rgba(16, 18, 22, {a}); border-radius: 12px;")
        self.original.setFont(QFont("Malgun Gothic", max(9, self.s.font_size - 6)))
        self.original.setStyleSheet("color: #b9c0cc; background: transparent;")
        self.translation.setFont(QFont("Malgun Gothic", self.s.font_size, QFont.Weight.DemiBold))
        self.translation.setStyleSheet("color: #ffffff; background: transparent;")
        self.original.setVisible(self.s.show_original)

    def showEvent(self, e):
        super().showEvent(e)
        exclude_from_capture(int(self.winId()))

    # ---- content ----
    def show_line(self, original: str, translation: str):
        self.original.setText(original)
        self.translation.setText(translation)
        self.history = (self.history + [(original, translation)])[-self.s.history:]

    def clear_line(self):
        self.original.setText("")
        self.translation.setText("")

    # ---- lock (click-through) and moving ----
    def set_locked(self, locked: bool):
        self._locked = locked
        geo = self.geometry()
        self.setWindowFlag(Qt.WindowType.WindowTransparentForInput, locked)
        self.setGeometry(geo)
        self.show()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag is not None:
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, e):
        self._drag = None
        self.s.overlay_geometry = [self.x(), self.y(), self.width(), self.height()]
        self.s.save()

    def wheelEvent(self, e):          # unlocked: mouse wheel changes the font size
        self.s.font_size = max(10, min(48, self.s.font_size + (1 if e.angleDelta().y() > 0 else -1)))
        self.apply_style()
        self.s.save()
