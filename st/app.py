"""Control panel: pick a region, watch it (anime) or read it once (manga), language, lock the subtitle window."""

from __future__ import annotations

import os
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import QApplication, QComboBox, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from .config import Settings
from .overlay import Overlay
from .region import RegionPicker
from .worker import Pipeline

LANGS = [("ja", "일본어 → 한국어"), ("en", "영어 → 한국어"), ("ru", "러시아어 → 한국어")]


class Panel(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("화면 번역")
        self.s = Settings.load()
        self.overlay = Overlay(self.s)
        self.pipe = Pipeline(self.s)
        self.picker = RegionPicker()
        self._mode = "watch"

        self.lang = QComboBox(); self.lang.addItems([name for _, name in LANGS])
        self.lang.setCurrentIndex(next((i for i, (c, _) in enumerate(LANGS) if c == self.s.source_lang), 0))
        self.lang.currentIndexChanged.connect(self._lang)
        b_watch = QPushButton("애니: 영역 지정 후 계속 감시 (F8)")
        b_once = QPushButton("만화: 영역 지정 후 한 번 번역 (F9)")
        self.b_pause = QPushButton("일시정지 (F10)")
        self.b_lock = QPushButton("자막 창 잠금 (클릭 통과)")
        b_orig = QPushButton("원문 보이기/숨기기")
        self.state = QLabel("준비")
        self.state.setWordWrap(True)
        key = "DeepL 키 확인됨" if os.environ.get("DEEPL_API_KEY") else "⚠ DEEPL_API_KEY 환경변수가 없어요"
        self.key = QLabel(key)

        lay = QVBoxLayout(self)
        lay.addWidget(self.lang)
        for b in (b_watch, b_once):
            lay.addWidget(b)
        row = QHBoxLayout(); row.addWidget(self.b_pause); row.addWidget(self.b_lock); lay.addLayout(row)
        lay.addWidget(b_orig); lay.addWidget(self.key); lay.addWidget(self.state)

        b_watch.clicked.connect(lambda: self._pick("watch"))
        b_once.clicked.connect(lambda: self._pick("once"))
        self.b_pause.clicked.connect(self._pause)
        self.b_lock.clicked.connect(self._lock)
        b_orig.clicked.connect(self._orig)
        for k, fn in (("F8", lambda: self._pick("watch")), ("F9", lambda: self._pick("once")), ("F10", self._pause)):
            QShortcut(QKeySequence(k), self).activated.connect(fn)

        self.picker.done.connect(self._picked)
        self.pipe.subtitle.connect(self.overlay.show_line)
        self.pipe.cleared.connect(self.overlay.clear_line)
        self.pipe.status.connect(self.state.setText)
        self.pipe.failed.connect(lambda m: self.state.setText("오류: " + m))
        self.pipe.start()
        self.overlay.show()

    def _lang(self, i):
        self.s.source_lang = LANGS[i][0]
        self.s.save()

    def _pick(self, mode):
        self._mode = mode
        self.pipe.pause()
        self.picker.start()

    def _picked(self, rect):
        if rect is None:
            self.state.setText("영역 지정 취소")
            return
        self.s.region = list(rect)
        self.s.save()
        if self._mode == "watch":
            self.pipe.watch(rect)
            self.state.setText(f"감시 중 {rect}")
        else:
            self.pipe.once(rect)

    def _pause(self):
        if self.b_pause.text().startswith("일시정지"):
            self.pipe.pause(); self.b_pause.setText("다시 시작 (F10)"); self.state.setText("일시정지")
        elif self.s.region:
            self.pipe.watch(self.s.region); self.b_pause.setText("일시정지 (F10)"); self.state.setText("감시 중")

    def _lock(self):
        locked = not self.overlay._locked
        self.overlay.set_locked(locked)
        self.b_lock.setText("자막 창 잠금 해제 (이동·글자 크기)" if locked else "자막 창 잠금 (클릭 통과)")

    def _orig(self):
        self.s.show_original = not self.s.show_original
        self.overlay.apply_style(); self.s.save()

    def closeEvent(self, e):
        self.pipe.stop(); self.pipe.wait(2000)
        self.overlay.close()
        super().closeEvent(e)


def main():
    app = QApplication(sys.argv)
    p = Panel()
    p.resize(360, 260)
    p.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
