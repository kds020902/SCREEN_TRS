"""Build the Windows app folder:  .venv\Scripts\python build_exe.py

Output: dist\ScreenTranslator\ScreenTranslator.exe (one folder, not one file: torch + CUDA are several GB and a
one-file exe would unpack them to a temp folder on every start). The project's downloaded models (cache\) are copied next to the exe.
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TV = Path(importlib.util.find_spec("torchvision").origin).parent   # torchvision package folder in .venv
args = [
    sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed",
    "--name", "ScreenTranslator",
    "--distpath", str(ROOT / "dist"), "--workpath", str(ROOT / "build"), "--specpath", str(ROOT / "build"),
    "--collect-all", "manga_ocr", "--collect-all", "easyocr", "--collect-all", "unidic_lite",
    "--collect-data", "transformers", "--copy-metadata", "transformers", "--copy-metadata", "tokenizers",
    "--copy-metadata", "huggingface-hub", "--copy-metadata", "safetensors", "--copy-metadata", "torch",
    "--hidden-import", "PyQt6.sip",
    "--collect-data", "kernels",                   # python_depends.json, read when transformers imports kernels
    "--collect-binaries", "torchvision",          # its DLLs; the ops library _C_stable.pyd is added below
    *[a for f in ("_C_stable.pyd", "image_stable.pyd")      # nms etc.: PyInstaller does not pick these up
      for a in ("--add-binary", f"{TV / f};torchvision")],
    str(ROOT / "run.py"),
]
code = subprocess.call(args, cwd=ROOT)
if code == 0 and (ROOT / "cache").exists():
    # ship the downloaded models with the app; Hugging Face keeps them as symlinks, so copy the real files
    import shutil
    shutil.copytree(ROOT / "cache", ROOT / "dist" / "ScreenTranslator" / "cache", symlinks=False, dirs_exist_ok=True)
raise SystemExit(code)
