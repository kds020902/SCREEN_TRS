"""The pipeline thread: capture -> (changed? settled?) -> OCR -> translate -> signal. Never touches the GUI directly."""

from __future__ import annotations

import time
import traceback

from PyQt6.QtCore import QMutex, QThread, pyqtSignal

from .engines import OCR, Translator, changed, grab


class Pipeline(QThread):
    subtitle = pyqtSignal(str, str)      # original, translation
    cleared = pyqtSignal()               # the text disappeared
    status = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, settings):
        super().__init__()
        self.s = settings
        self.ocr = OCR()
        self.tr = Translator(settings.target_lang)
        self._lock = QMutex()
        self._region = None
        self._watch = False
        self._once = False
        self._stop = False
        self._recent: list[str] = []

    # ---- called from the GUI thread ----
    def watch(self, region):
        self._set(region, watch=True)

    def once(self, region):
        self._set(region, once=True)

    def pause(self):
        self._set(self._region, watch=False)

    def stop(self):
        self._stop = True

    def _set(self, region, watch=False, once=False):
        self._lock.lock()
        self._region, self._watch, self._once = region, watch, once
        self._lock.unlock()

    # ---- worker thread ----
    def run(self):
        last_img, settled, pending, last_text = None, 0, False, ""
        while not self._stop:
            self._lock.lock()
            region, watch, once = self._region, self._watch, self._once
            self._once = False
            self._lock.unlock()
            if not region or not (watch or once):
                time.sleep(0.05)
                continue
            try:
                img = grab(region)
                if once:
                    self._handle(img, force=True)
                    last_img, pending = img, False
                    continue
                if changed(last_img, img, self.s.change_threshold):
                    last_img, settled, pending = img, 0, True
                elif pending:
                    settled += 1
                    if settled >= self.s.stable_frames:
                        pending = False
                        last_text = self._handle(img, previous=last_text)
            except Exception as e:      # keep the loop alive; show the reason
                self.failed.emit(f"{type(e).__name__}: {e}")
                traceback.print_exc()
                time.sleep(1.0)
            time.sleep(self.s.interval_ms / 1000)

    def _handle(self, img, previous: str = "", force: bool = False) -> str:
        lang = self.s.source_lang
        self.status.emit("글자 읽는 중…")
        text = self.ocr.read(img, lang)
        if not text:
            self.cleared.emit()
            self.status.emit("글자 없음")
            return ""
        if text == previous and not force:
            self.status.emit("같은 대사")
            return text
        self.status.emit("번역 중…")
        out = self.tr.translate(text, lang, context="\n".join(self._recent[-3:]))
        self._recent.append(text)
        self.subtitle.emit(text, out)
        self.status.emit("완료")
        return text
