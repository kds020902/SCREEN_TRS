"""Subtitle history window: keeps past lines, supports click-to-copy, excluded from capture."""

from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .winapi import exclude_from_capture


class HistoryWindow(QWidget):
    def __init__(self, max_entries: int = 100):
        super().__init__(None, Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("지난 대사 기록")
        self.resize(440, 460)
        self.max_entries = max(10, max_entries)
        self._entries: list[tuple[str, str, str]] = []  # (time_str, original, translation)

        self.setStyleSheet(
            """
            QWidget { background: #14171d; color: #eef2f7; font-family: 'Malgun Gothic'; }
            QListWidget {
                background: #1b2028; border: 1px solid #2c3442; border-radius: 8px;
                padding: 4px; outline: none;
            }
            QListWidget::item {
                padding: 8px 10px; border-bottom: 1px solid #262d3a;
            }
            QListWidget::item:selected {
                background: #273247; color: #ffffff; border-radius: 6px;
            }
            QPushButton {
                background: #252c38; color: #e2e8f0; border: 1px solid #364152;
                border-radius: 6px; padding: 5px 10px;
            }
            QPushButton:hover { background: #313b4b; }
            QLabel#hint { color: #94a3b8; font-size: 11px; }
            """
        )

        self.list_widget = QListWidget(self)
        self.list_widget.setWordWrap(True)
        self.list_widget.setFont(QFont("Malgun Gothic", 10))
        self.list_widget.itemClicked.connect(self._copy_translation)
        self.list_widget.itemDoubleClicked.connect(self._copy_both)

        self.chk_top = QCheckBox("항상 위", self)
        self.chk_top.setChecked(True)
        self.chk_top.toggled.connect(self._toggle_top)

        self.btn_clear = QPushButton("기록 지우기", self)
        self.btn_clear.clicked.connect(self.clear)

        self.hint = QLabel("클릭: 번역 복사 · 더블클릭: 원문+번역 복사", self)
        self.hint.setObjectName("hint")

        top_bar = QHBoxLayout()
        top_bar.addWidget(self.chk_top)
        top_bar.addStretch(1)
        top_bar.addWidget(self.btn_clear)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(8)
        lay.addLayout(top_bar)
        lay.addWidget(self.list_widget, 1)
        lay.addWidget(self.hint)

    def showEvent(self, e):
        super().showEvent(e)
        exclude_from_capture(int(self.winId()))

    def add_line(self, original: str, translation: str) -> None:
        original = (original or "").strip()
        translation = (translation or "").strip()
        if not original and not translation:
            return
        ts = datetime.now().strftime("%H:%M:%S")
        self._entries.append((ts, original, translation))
        if len(self._entries) > self.max_entries:
            self._entries = self._entries[-self.max_entries :]
            self.list_widget.takeItem(0)

        text = f"[{ts}] {translation}" if not original else f"[{ts}] {translation}\n{original}"
        item = QListWidgetItem(text)
        item.setData(Qt.ItemDataRole.UserRole, (original, translation))
        self.list_widget.addItem(item)
        self.list_widget.scrollToBottom()

    def clear(self) -> None:
        self._entries.clear()
        self.list_widget.clear()
        self.hint.setText("기록을 비웠어요")

    @property
    def entries(self) -> list[tuple[str, str, str]]:
        return list(self._entries)

    def _copy_translation(self, item: QListWidgetItem) -> None:
        _, translation = item.data(Qt.ItemDataRole.UserRole)
        cb = QApplication.clipboard()
        if cb is not None:
            cb.setText(translation)
        self.hint.setText("번역문을 클립보드에 복사했어요")

    def _copy_both(self, item: QListWidgetItem) -> None:
        original, translation = item.data(Qt.ItemDataRole.UserRole)
        cb = QApplication.clipboard()
        if cb is not None:
            cb.setText(f"{original}\n{translation}" if original else translation)
        self.hint.setText("원문과 번역문을 함께 복사했어요")

    def _toggle_top(self, checked: bool) -> None:
        geo = self.geometry()
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, checked)
        self.setGeometry(geo)
        self.show()
        exclude_from_capture(int(self.winId()))

    def closeEvent(self, e):
        # Hide instead of destroying so past lines remain accessible when reopened.
        e.ignore()
        self.hide()
