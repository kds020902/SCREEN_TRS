"""Paths and settings. Everything (models, caches, settings) stays under the project folder on D:."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

import sys

# Next to the .exe when packaged (PyInstaller), else the project folder: models, caches and settings stay there (D:).
ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache"
SETTINGS = ROOT / "settings.json"

# model downloads (Hugging Face for manga-ocr, EasyOCR weights) go to D:, not the user profile on C:
os.environ.setdefault("HF_HOME", str(CACHE / "huggingface"))
os.environ.setdefault("TORCH_HOME", str(CACHE / "torch"))
EASYOCR_DIR = CACHE / "easyocr"


@dataclass
class Settings:
    source_lang: str = "ja"            # "ja", "en" or "ru"
    target_lang: str = "KO"            # DeepL target
    interval_ms: int = 500             # anime mode: how often the region is looked at
    change_threshold: float = 4.0      # mean absolute pixel difference (0-255) that counts as "changed"
    stable_frames: int = 1             # the picture must stay the same this many checks before OCR (text still appearing)
    region: list[int] = field(default_factory=list)      # x, y, w, h in physical pixels
    overlay_geometry: list[int] = field(default_factory=list)
    font_size: int = 20
    opacity: float = 0.78
    show_original: bool = True
    history: int = 8

    @classmethod
    def load(cls) -> "Settings":
        if SETTINGS.exists():
            data = json.loads(SETTINGS.read_text(encoding="utf-8"))
            return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
        return cls()

    def save(self) -> None:
        SETTINGS.write_text(json.dumps(asdict(self), indent=1, ensure_ascii=False), encoding="utf-8")
