"""Capture, OCR and translation. Heavy models load lazily on first use (in the worker thread)."""

from __future__ import annotations

import os
from collections import OrderedDict

import mss
import numpy as np
from PIL import Image

from .config import EASYOCR_DIR


def grab(region: list[int] | tuple[int, int, int, int]) -> Image.Image:
    x, y, w, h = region
    with mss.mss() as s:
        shot = s.grab({"left": x, "top": y, "width": w, "height": h})
    return Image.frombytes("RGB", shot.size, shot.rgb)


def changed(a: Image.Image | None, b: Image.Image, threshold: float) -> bool:
    if a is None or a.size != b.size:
        return True
    small = (max(1, b.width // 4), max(1, b.height // 4))
    x = np.asarray(a.convert("L").resize(small), np.float32)
    y = np.asarray(b.convert("L").resize(small), np.float32)
    return float(np.abs(x - y).mean()) > threshold


class OCR:
    """Japanese: manga-ocr (vertical text, furigana); English and Russian: EasyOCR (Russian with the Cyrillic model,
    which also reads Latin letters). GPU when CUDA is available."""

    EASYOCR_LANGS = {"en": ["en"], "ru": ["ru", "en"]}

    def __init__(self):
        self._ja = None
        self._readers = {}

    def read(self, image: Image.Image, lang: str) -> str:
        if lang == "ja":
            if self._ja is None:
                from manga_ocr import MangaOcr
                self._ja = MangaOcr()
            return self._ja(image).strip()
        if lang not in self._readers:
            import easyocr
            import torch
            EASYOCR_DIR.mkdir(parents=True, exist_ok=True)
            self._readers[lang] = easyocr.Reader(self.EASYOCR_LANGS[lang], gpu=torch.cuda.is_available(),
                                                 model_storage_directory=str(EASYOCR_DIR),
                                                 user_network_directory=str(EASYOCR_DIR), verbose=False)
        lines = self._readers[lang].readtext(np.asarray(image), detail=0, paragraph=True)
        return " ".join(s.strip() for s in lines if s.strip())


class Translator:
    """DeepL. The key comes from the app settings (st/secret.py, DPAPI-encrypted) or, if none was entered there,
    from the environment variable DEEPL_API_KEY."""

    def __init__(self, target: str = "KO", cache_size: int = 500):
        self.target = target
        self._client = None
        self._cache: OrderedDict[tuple[str, str], str] = OrderedDict()
        self._size = cache_size

    def _deepl(self):
        if self._client is None:
            from .secret import load_key
            key = load_key() or os.environ.get("DEEPL_API_KEY")
            if not key:
                raise RuntimeError("DeepL 키가 없습니다. 제어판의 'DeepL 키 설정'에서 입력하세요")
            import deepl
            self._client = deepl.DeepLClient(key)
        return self._client

    def reset_key(self) -> None:
        """The key was changed in the app: connect again with the new key on the next translation."""
        self._client = None

    def translate(self, text: str, source: str, context: str = "") -> str:
        key = (source, text)
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        kwargs = {"source_lang": source.upper(), "target_lang": self.target}
        if context:
            kwargs["context"] = context       # previous lines: tone and names (not billed)
        out = self._deepl().translate_text(text, **kwargs).text
        self._cache[key] = out
        if len(self._cache) > self._size:
            self._cache.popitem(last=False)
        return out
