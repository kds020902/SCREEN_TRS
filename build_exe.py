"""Build the Windows app folder:  .venv\Scripts\python build_exe.py

Output: dist\ScreenTranslator\ScreenTranslator.exe (one folder, not one file: torch + CUDA are several GB and a
one-file exe would unpack them to a temp folder on every start). Models are not bundled: they download on first use
into dist\ScreenTranslator\cache (or copy the project's cache folder there to skip the download).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
args = [
    sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed",
    "--name", "ScreenTranslator",
    "--distpath", str(ROOT / "dist"), "--workpath", str(ROOT / "build"), "--specpath", str(ROOT / "build"),
    "--collect-all", "manga_ocr", "--collect-all", "easyocr", "--collect-all", "unidic_lite",
    "--collect-data", "transformers", "--copy-metadata", "transformers", "--copy-metadata", "tokenizers",
    "--copy-metadata", "huggingface-hub", "--copy-metadata", "safetensors", "--copy-metadata", "torch",
    "--hidden-import", "PyQt6.sip",
    str(ROOT / "run.py"),
]
raise SystemExit(subprocess.call(args, cwd=ROOT))
