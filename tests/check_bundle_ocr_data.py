r"""Check the actual frozen OCR dependency data, without a GPU or API key.

Run after building: .venv\Scripts\python tests/check_bundle_ocr_data.py
An alternative ScreenTranslator folder may be passed as the first argument.
"""

import json
import sys
from pathlib import Path


def check(bundle: Path) -> None:
    resource = bundle / "_internal" / "kernels" / "_internals" / "python_depends.json"
    if not resource.is_file():
        raise FileNotFoundError(f"Frozen OCR dependency data is missing: {resource}")
    data = json.loads(resource.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not {"general", "backends"}.issubset(data):
        raise ValueError(f"Invalid kernels dependency data: {resource}")
    print(f"BUNDLE_OCR_DATA_OK: {resource}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else root / "dist" / "ScreenTranslator")
