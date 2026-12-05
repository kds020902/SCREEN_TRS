"""The subtitle window: always on top, translucent, excluded from screen capture, click-through when locked."""

from __future__ import annotations

from PyQt6.QtCore import QPoint, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QSizeGrip,
    QVBoxLayout,
    QWidget,
)

from .winapi import exclude_from_capture


class Overlay(QWidget):
    line_added = pyqtSignal(str, str)
    capture_exclude_failed = pyqtSignal()

    def __init__(self, settings):
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool,
        )
        self.s = settings
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setMinimumSize(260, 84)
        self._locked = False
        self._drag: QPoint | None = None
        self.history: list[tuple[str, str]] = []

        self.box = QWidget(self)
        self.box.setObjectName("subtitleBox")
        lay = QVBoxLayout(self.box)
        lay.setContentsMargins(18, 10, 18, 10)
        lay.setSpacing(4)

        self.edit_hint = QLabel("잠금 해제 상태 · 드래그: 이동 · 휠: 글자 크기 · 우하단: 크기 조절", self.box)
        self.edit_hint.setFont(QFont("Malgun Gothic", 8))
        self.edit_hint.setStyleSheet("color: rgba(148, 163, 184, 210); background: transparent;")
        lay.addWidget(self.edit_hint)

        self.original = QLabel("", self.box)
        self.translation = QLabel("영역을 지정하면 여기에 번역이 나와요", self.box)
        for lab in (self.original, self.translation):
            lab.setWordWrap(True)
            lab.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            lab.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
            lay.addWidget(lab)

        shadow = QGraphicsDropShadowEffect(self.translation)
        shadow.setBlurRadius(6)
        shadow.setOffset(0, 1)
        shadow.setColor(QColor(0, 0, 0, 210))
        self.translation.setGraphicsEffect(shadow)

        bottom = QHBoxLayout()
        bottom.setContentsMargins(0, 0, 0, 0)
        bottom.addStretch(1)
        self.grip = QSizeGrip(self.box)
        self.grip.setFixedSize(14, 14)
        self.grip.setStyleSheet("background: transparent;")
        bottom.addWidget(self.grip, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)
        lay.addLayout(bottom)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.box)

        self.apply_style()
        g = settings.overlay_geometry
        self.setGeometry(*(g if len(g) == 4 else (200, 800, 900, 140)))

    def apply_style(self):
        opacity = max(0.15, min(0.98, float(self.s.opacity)))
        a = int(255 * opacity)
        border = "1px solid rgba(255, 255, 255, 28)" if self._locked else "1.5px dashed rgba(148, 163, 184, 170)"
        self.box.setStyleSheet(
            f"#subtitleBox {{ background: rgba(14, 17, 23, {a}); border-radius: 14px; border: {border}; }}"
        )
        self.original.setFont(QFont("Malgun Gothic", max(9, self.s.font_size - 6)))
        self.original.setStyleSheet("color: #cbd5e1; background: transparent;")
        self.translation.setFont(QFont("Malgun Gothic", self.s.font_size, QFont.Weight.DemiBold))
        self.translation.setStyleSheet("color: #ffffff; background: transparent;")
        self.original.setVisible(self.s.show_original and bool(self.original.text()))
        self.edit_hint.setVisible(not self._locked)
        self.grip.setVisible(not self._locked)

    def _apply_capture_exclude(self) -> bool:
        ok = exclude_from_capture(int(self.winId()))
        if not ok:
            self.capture_exclude_failed.emit()
        return ok

    def showEvent(self, e):
        super().showEvent(e)
        self._apply_capture_exclude()

    # ---- content ----
    def show_line(self, original: str, translation: str):
        self.original.setText(original)
        self.translation.setText(translation)
        self.original.setVisible(self.s.show_original and bool(original))
        self.history = (self.history + [(original, translation)])[-self.s.history :]
        self.line_added.emit(original, translation)

    def clear_line(self):
        self.original.setText("")
        self.translation.setText("")
        self.original.setVisible(False)

    # ---- appearance helpers ----
    def set_opacity(self, opacity: float):
        self.s.opacity = round(max(0.15, min(0.98, float(opacity))), 2)
        self.apply_style()
        self.s.save()

    def set_font_size(self, size: int):
        self.s.font_size = max(10, min(48, int(size)))
        self.apply_style()
        self.s.save()

    # ---- lock (click-through) and moving ----
    def set_locked(self, locked: bool):
        self._locked = locked
        geo = self.geometry()
        self.setWindowFlag(Qt.WindowType.WindowTransparentForInput, locked)
        self.setGeometry(geo)
        self.apply_style()
        self.show()
        # Re-apply after setWindowFlag because Qt may recreate the native HWND on Windows.
        self._apply_capture_exclude()

    def _save_geometry(self):
        self.s.overlay_geometry = [self.x(), self.y(), self.width(), self.height()]
        self.s.save()

    def mousePressEvent(self, e):
        if not self._locked and e.button() == Qt.MouseButton.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag is not None:
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, e):
        if self._drag is not None:
            self._drag = None
            self._save_geometry()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if not self._locked and self.isVisible():
            self.s.overlay_geometry = [self.x(), self.y(), self.width(), self.height()]

    def wheelEvent(self, e):          # unlocked: mouse wheel changes the font size
        if not self._locked:
            self.set_font_size(self.s.font_size + (1 if e.angleDelta().y() > 0 else -1))
