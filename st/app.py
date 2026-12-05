"""Control panel: pick a region and keep translating it, language, overlay UX & global hotkeys."""

from __future__ import annotations

import os
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from .config import Settings
from .secret import delete_key, load_key, save_key
from .history import HistoryWindow
from .hotkeys import GlobalHotkeys
from .overlay import Overlay
from .region import RegionPicker
from .worker import Pipeline

LANGS = [("ja", "일본어 → 한국어"), ("en", "영어 → 한국어"), ("ru", "러시아어 → 한국어")]

PANEL_STYLE = """
QWidget#panelRoot {
    background: #11151d;
    color: #eef2f7;
    font-family: 'Malgun Gothic';
    font-size: 13px;
}
QFrame.card {
    background: #181e29;
    border: 1px solid #273142;
    border-radius: 10px;
}
QLabel.sectionTitle {
    color: #94a3b8;
    font-size: 11px;
    font-weight: 600;
}
QComboBox {
    background: #1f2735;
    color: #f8fafc;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 6px 10px;
}
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView {
    background: #1f2735;
    color: #f8fafc;
    selection-background-color: #3b82f6;
}
QPushButton {
    background: #232c3b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 8px 10px;
    font-weight: 600;
}
QPushButton:hover { background: #2d384b; }
QPushButton:pressed { background: #1c2430; }
QPushButton#primaryAnime {
    background: #2563eb;
    border: 1px solid #3b82f6;
    color: #ffffff;
}
QPushButton#primaryAnime:hover { background: #1d4ed8; }
QPushButton#primaryManga {
    background: #059669;
    border: 1px solid #10b981;
    color: #ffffff;
}
QPushButton#primaryManga:hover { background: #047857; }
QPushButton#miniBtn {
    padding: 4px 10px;
    min-width: 28px;
}
QPushButton[active="true"] {
    background: #334155;
    border: 1px solid #60a5fa;
    color: #ffffff;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #263042;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #60a5fa;
    width: 14px;
    height: 14px;
    margin: -4px 0;
    border-radius: 7px;
}
QLabel#keyOk {
    color: #4ade80;
    font-size: 11px;
    font-weight: 600;
}
QLabel#keyWarn {
    color: #fbbf24;
    font-size: 11px;
    font-weight: 600;
}
QLabel#warnBanner {
    background: rgba(245, 158, 11, 0.14);
    color: #fde68a;
    border: 1px solid rgba(245, 158, 11, 0.45);
    border-radius: 8px;
    padding: 6px 8px;
    font-size: 11px;
}
QLabel#stateLabel {
    color: #cbd5e1;
    font-size: 12px;
}
"""


class Panel(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.WindowStaysOnTopHint)
        self.setObjectName("panelRoot")
        self.setWindowTitle("화면 번역")
        self.setStyleSheet(PANEL_STYLE)

        self.s = Settings.load()
        self.overlay = Overlay(self.s)
        self.history_win = HistoryWindow(max_entries=max(50, self.s.history * 10))
        self.pipe = Pipeline(self.s)
        self.picker = RegionPicker()
        self.hotkeys = GlobalHotkeys()
        self._paused = False
        self._overlay_hidden = False

        # --- Language & Key card ---
        top_card = QFrame(self)
        top_card.setProperty("class", "card")
        top_lay = QVBoxLayout(top_card)
        top_lay.setContentsMargins(12, 10, 12, 10)
        top_lay.setSpacing(6)

        hdr = QHBoxLayout()
        title = QLabel("번역 언어")
        title.setProperty("class", "sectionTitle")
        self.key = QLabel("")
        self.b_key = QPushButton("DeepL 키 설정")
        self.b_key.setObjectName("miniBtn")
        self.b_key.clicked.connect(self._edit_key)
        self._refresh_key_label()
        hdr.addWidget(title)
        hdr.addStretch(1)
        hdr.addWidget(self.key)
        hdr.addWidget(self.b_key)
        top_lay.addLayout(hdr)

        self.lang = QComboBox()
        self.lang.addItems([name for _, name in LANGS])
        self.lang.setCurrentIndex(next((i for i, (c, _) in enumerate(LANGS) if c == self.s.source_lang), 0))
        self.lang.currentIndexChanged.connect(self._lang)
        top_lay.addWidget(self.lang)

        # --- Primary actions card ---
        act_card = QFrame(self)
        act_card.setProperty("class", "card")
        act_lay = QVBoxLayout(act_card)
        act_lay.setContentsMargins(12, 10, 12, 10)
        act_lay.setSpacing(8)

        b_watch = QPushButton("영역 지정 후 지속 번역 (F8)")
        b_watch.setObjectName("primaryAnime")
        act_lay.addWidget(b_watch)

        row1 = QHBoxLayout()
        row1.setSpacing(6)
        self.b_pause = QPushButton("일시정지 (F10)")
        self.b_hide = QPushButton("자막 숨기기 (F11)")
        row1.addWidget(self.b_pause)
        row1.addWidget(self.b_hide)
        act_lay.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(6)
        self.b_lock = QPushButton("자막 잠금 (클릭 통과)")
        self.b_orig = QPushButton("원문 표시" if self.s.show_original else "원문 숨김")
        self.b_orig.setProperty("active", self.s.show_original)
        self.b_hist = QPushButton("대사 기록")
        row2.addWidget(self.b_lock, 2)
        row2.addWidget(self.b_orig, 1)
        row2.addWidget(self.b_hist, 1)
        act_lay.addLayout(row2)

        # --- Appearance card (Opacity & Font size) ---
        style_card = QFrame(self)
        style_card.setProperty("class", "card")
        style_lay = QVBoxLayout(style_card)
        style_lay.setContentsMargins(12, 10, 12, 10)
        style_lay.setSpacing(8)

        op_row = QHBoxLayout()
        op_lbl = QLabel("배경 투명도")
        op_lbl.setProperty("class", "sectionTitle")
        self.op_val = QLabel(f"{int(round(self.s.opacity * 100))}%")
        self.op_val.setProperty("class", "sectionTitle")
        self.op_slider = QSlider(Qt.Orientation.Horizontal)
        self.op_slider.setRange(15, 98)
        self.op_slider.setValue(int(round(self.s.opacity * 100)))
        self.op_slider.valueChanged.connect(self._opacity_changed)
        op_row.addWidget(op_lbl)
        op_row.addWidget(self.op_slider, 1)
        op_row.addWidget(self.op_val)
        style_lay.addLayout(op_row)

        font_row = QHBoxLayout()
        font_lbl = QLabel("글자 크기")
        font_lbl.setProperty("class", "sectionTitle")
        b_font_down = QPushButton("-")
        b_font_down.setObjectName("miniBtn")
        b_font_up = QPushButton("+")
        b_font_up.setObjectName("miniBtn")
        self.font_val = QLabel(f"{self.s.font_size}pt")
        self.font_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.font_val.setMinimumWidth(42)
        b_font_down.clicked.connect(lambda: self._step_font(-2))
        b_font_up.clicked.connect(lambda: self._step_font(2))
        font_row.addWidget(font_lbl)
        font_row.addStretch(1)
        font_row.addWidget(b_font_down)
        font_row.addWidget(self.font_val)
        font_row.addWidget(b_font_up)
        style_lay.addLayout(font_row)

        # --- Warning & Status ---
        self.warn = QLabel("")
        self.warn.setObjectName("warnBanner")
        self.warn.setWordWrap(True)
        self.warn.setVisible(False)

        self.state = QLabel("준비 완료 · F8로 번역할 영역을 지정하세요")
        self.state.setObjectName("stateLabel")
        self.state.setWordWrap(True)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)
        lay.addWidget(top_card)
        lay.addWidget(act_card)
        lay.addWidget(style_card)
        lay.addWidget(self.warn)
        lay.addWidget(self.state)

        # --- Signals ---
        b_watch.clicked.connect(self._pick)
        self.b_pause.clicked.connect(self._pause)
        self.b_hide.clicked.connect(self._toggle_overlay)
        self.b_lock.clicked.connect(self._lock)
        self.b_orig.clicked.connect(self._orig)
        self.b_hist.clicked.connect(self._toggle_history)

        self.picker.done.connect(self._picked)
        self.picker.failed.connect(self._pick_failed)
        self.overlay.line_added.connect(self.history_win.add_line)
        self.overlay.capture_exclude_failed.connect(self._capture_exclude_warn)

        self.pipe.subtitle.connect(self.overlay.show_line)
        self.pipe.cleared.connect(self.overlay.clear_line)
        self.pipe.status.connect(self.state.setText)
        self.pipe.failed.connect(lambda m: self.state.setText("오류: " + m))

        self._setup_shortcuts()
        self.pipe.start()
        self.overlay.show()

    def _setup_shortcuts(self):
        bindings = [
            ("F8", self._pick),
            ("F10", self._pause),
            ("F11", self._toggle_overlay),
        ]
        failed_global = []
        for k, fn in bindings:
            # Always keep local QShortcut as fallback when panel has focus.
            QShortcut(QKeySequence(k), self).activated.connect(fn)
            if not self.hotkeys.register(k, fn):
                failed_global.append(k)
        if failed_global:
            self.state.setText(
                f"전역 단축키 일부 미등록({', '.join(failed_global)}) · 제어판이 선택된 상태에서는 동작해요"
            )

    def _refresh_key_label(self):
        source = "앱 설정" if load_key() else ("환경변수" if os.environ.get("DEEPL_API_KEY") else "")
        self.key.setText(f"● DeepL 키 확인됨 ({source})" if source else "⚠ DeepL 키 없음")
        self.key.setObjectName("keyOk" if source else "keyWarn")
        self.key.style().unpolish(self.key)
        self.key.style().polish(self.key)

    def _edit_key(self):
        """Enter / replace / remove the DeepL key. Checked with DeepL before it is saved (encrypted, this PC only)."""
        from PyQt6.QtWidgets import QInputDialog, QLineEdit, QMessageBox
        key, ok = QInputDialog.getText(self, "DeepL 키 설정",
                                       "DeepL API 키를 붙여넣으세요. 비워 두고 확인하면 저장된 키를 지웁니다.\n"
                                       "키는 이 PC의 현재 Windows 사용자만 풀 수 있게 암호화해 저장합니다.",
                                       QLineEdit.EchoMode.Password)
        if not ok:
            return
        key = key.strip()
        if not key:
            delete_key()
        else:
            try:
                import deepl
                usage = deepl.DeepLClient(key).get_usage()
            except Exception as e:      # wrong key, no network, ...
                QMessageBox.warning(self, "DeepL 키 확인 실패", f"키를 확인하지 못했어요.\n{type(e).__name__}: {e}")
                return
            save_key(key)
            c = usage.character
            if c and c.limit:
                self.state.setText(f"DeepL 키 저장됨 · 이번 달 사용량 {c.count:,} / {c.limit:,}자")
        self.pipe.tr.reset_key()
        self._refresh_key_label()

    def _refresh_btn(self, btn: QPushButton, active: bool):
        btn.setProperty("active", active)
        btn.style().unpolish(btn)
        btn.style().polish(btn)

    def _lang(self, i):
        self.s.source_lang = LANGS[i][0]
        self.s.save()
        self.pipe.language_changed()

    def _pick(self):
        self._paused = False
        self.b_pause.setText("일시정지 (F10)")
        self._refresh_btn(self.b_pause, False)
        self.pipe.pause()
        self.picker.start()

    def _picked(self, rect):
        if rect is None:
            self.state.setText("영역 지정 취소")
            return
        self.s.region = list(rect)
        self.s.save()
        if self._overlay_hidden:
            self._toggle_overlay()
        self.pipe.watch(rect)
        self.state.setText(f"번역 중 {rect}")

    def _pick_failed(self, message: str):
        self.state.setText("영역 오류: " + message)

    def _capture_exclude_warn(self):
        self.warn.setText("⚠ 자막 창 캡처 제외에 실패했어요. 자막 창을 번역 영역 밖에 배치해 주세요.")
        self.warn.setVisible(True)

    def _pause(self):
        if not self._paused:
            self.pipe.pause()
            self._paused = True
            self.b_pause.setText("다시 시작 (F10)")
            self._refresh_btn(self.b_pause, True)
            self.state.setText("일시정지")
        elif self.s.region:
            self.pipe.watch(self.s.region)
            self._paused = False
            self.b_pause.setText("일시정지 (F10)")
            self._refresh_btn(self.b_pause, False)
            self.state.setText("번역 중")
        else:
            self.state.setText("먼저 F8로 영역을 지정해 주세요")

    def _toggle_overlay(self):
        self._overlay_hidden = not self._overlay_hidden
        if self._overlay_hidden:
            self.overlay.hide()
            self.b_hide.setText("자막 보이기 (F11)")
            self._refresh_btn(self.b_hide, True)
        else:
            self.overlay.show()
            self.b_hide.setText("자막 숨기기 (F11)")
            self._refresh_btn(self.b_hide, False)

    def _lock(self):
        locked = not self.overlay._locked
        self.overlay.set_locked(locked)
        self.b_lock.setText("잠금 해제 (이동·크기)" if locked else "자막 잠금 (클릭 통과)")
        self._refresh_btn(self.b_lock, locked)

    def _orig(self):
        self.s.show_original = not self.s.show_original
        self.overlay.apply_style()
        self.s.save()
        self.b_orig.setText("원문 표시" if self.s.show_original else "원문 숨김")
        self._refresh_btn(self.b_orig, self.s.show_original)

    def _toggle_history(self):
        if self.history_win.isVisible():
            self.history_win.hide()
        else:
            self.history_win.show()
            self.history_win.raise_()

    def _opacity_changed(self, value: int):
        self.op_val.setText(f"{value}%")
        self.overlay.set_opacity(value / 100.0)

    def _step_font(self, delta: int):
        self.overlay.set_font_size(self.s.font_size + delta)
        self.font_val.setText(f"{self.s.font_size}pt")

    def closeEvent(self, e):
        self.hotkeys.unregister_all()
        self.pipe.stop()
        self.pipe.wait(2000)
        self.overlay.close()
        self.history_win.hide()
        self.history_win.deleteLater()
        super().closeEvent(e)


def main():
    app = QApplication(sys.argv)
    p = Panel()
    p.resize(400, 420)
    p.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
