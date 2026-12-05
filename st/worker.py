"""The pipeline thread: capture -> (changed? settled?) -> OCR -> translate -> signal. Never touches the GUI directly.

Every change of region, mode or language bumps a generation number. A result is only shown if the generation is still
the one it started with, so a slow OCR/translation of the old region never overwrites the new one; the change detector
and the "same line" memory start fresh with each generation.
"""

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
        self._gen = 0
        self._recent: list[str] = []

    # ---- called from the GUI thread ----
    def watch(self, region):
        self._set(region, watch=True)

    def once(self, region):
        self._set(region, once=True)

    def pause(self):
        self._set(self._region, watch=False)

    def language_changed(self):
        """The source language changed: forget the old lines (context, change detector)."""
        self._set(self._region, watch=self._watch)

    def stop(self):
        self._stop = True

    def _set(self, region, watch=False, once=False):
        self._lock.lock()
        self._region, self._watch, self._once = region, watch, once
        self._gen += 1
        self._lock.unlock()

    def _current(self, gen: int) -> bool:
        self._lock.lock()
        ok = gen == self._gen and not self._stop
        self._lock.unlock()
        return ok

    # ---- worker thread ----
    def run(self):
        self._warm_up()
        seen_gen, last_img, settled, pending, last_text = -1, None, 0, False, ""
        while not self._stop:
            self._lock.lock()
            region, watch, once, gen = self._region, self._watch, self._once, self._gen
            self._once = False
            self._lock.unlock()
            if gen != seen_gen:                      # new region / mode / language: start fresh
                seen_gen, last_img, settled, pending, last_text = gen, None, 0, False, ""
                self._recent = []
            if not region or not (watch or once):
                time.sleep(0.05)
                continue
            try:
                img = grab(region)
                if once:
                    self._handle(img, gen, force=True)
                    last_img, pending = img, False
                    continue
                if changed(last_img, img, self.s.change_threshold):
                    last_img, settled, pending = img, 0, True
                elif pending:
                    settled += 1
                    if settled >= self.s.stable_frames:
                        pending = False
                        last_text = self._handle(img, gen, previous=last_text)
            except Exception as e:      # keep the loop alive; show the reason
                self.failed.emit(f"{type(e).__name__}: {e}")
                traceback.print_exc()
                time.sleep(1.0)
            time.sleep(self.s.interval_ms / 1000)

    def _warm_up(self):
        """Load the OCR model of the current language at start, so the first line does not wait ~30 s."""
        try:
            self.status.emit("글자 인식 모델 준비 중… (처음 한 번)")
            from PIL import Image
            self.ocr.read(Image.new("RGB", (64, 64), "white"), self.s.source_lang)
            self.status.emit("준비 완료")
        except Exception as e:
            self.failed.emit(f"모델 준비 실패 {type(e).__name__}: {e}")

    def _handle(self, img, gen: int, previous: str = "", force: bool = False) -> str:
        lang = self.s.source_lang
        self.status.emit("글자 읽는 중…")
        text = self.ocr.read(img, lang)
        if not self._current(gen):
            return previous                          # region/mode changed while reading: drop the old result
        if not text:
            self.cleared.emit()
            self.status.emit("글자 없음")
            return ""
        if text == previous and not force:
            self.status.emit("같은 대사")
            return text
        self.status.emit("번역 중…")
        out = self.tr.translate(text, lang, context="\n".join(self._recent[-3:]))
        if not self._current(gen):
            return previous
        self._recent.append(text)
        self.subtitle.emit(text, out)
        self.status.emit("완료")
        return text
