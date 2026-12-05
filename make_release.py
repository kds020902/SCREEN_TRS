"""Pack dist\\ScreenTranslator into a split 7z archive for GitHub Releases (one file there may be at most 2 GB).

    .venv\\Scripts\\python make_release.py [version]          e.g. v0.1.0

Output: release\\ScreenTranslator-<version>-win64.7z.001, .002, ... (1.9 GB each) and SHA256SUMS.txt.
The user's own settings.json is left out; docs\\사용법.txt and LICENSE are put in. Open the .001 part with 7-Zip.
"""

from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path

import multivolumefile
import py7zr

ROOT = Path(__file__).resolve().parent
APP = ROOT / "dist" / "ScreenTranslator"
OUT = ROOT / "release"
VOLUME = 1900 * 1024 * 1024
SKIP = {"settings.json", "deepl_key.bin"}          # personal settings and the encrypted DeepL key never ship


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "dev"
    if not (APP / "ScreenTranslator.exe").exists():
        raise SystemExit("dist\\ScreenTranslator\\ScreenTranslator.exe 이 없습니다. 먼저 build_exe.py 를 실행하세요.")
    for extra in (ROOT / "docs" / "사용법.txt", ROOT / "LICENSE", ROOT / "THIRD_PARTY_NOTICES.md"):
        if extra.exists():
            shutil.copy2(extra, APP / extra.name)
    if (ROOT / "licenses").exists():          # third-party license texts (Codex: collect_licenses.py)
        shutil.copytree(ROOT / "licenses", APP / "licenses", dirs_exist_ok=True)
    OUT.mkdir(exist_ok=True)
    base = OUT / f"ScreenTranslator-{version}-win64.7z"
    for old in OUT.glob(base.name + ".*"):
        old.unlink()
    files = [p for p in APP.rglob("*") if p.is_file() and p.name not in SKIP]
    with multivolumefile.open(base, mode="wb", volume=VOLUME) as vol:
        with py7zr.SevenZipFile(vol, "w", filters=[{"id": py7zr.FILTER_LZMA2, "preset": 1}]) as z:
            for p in files:
                z.write(p, f"ScreenTranslator/{p.relative_to(APP).as_posix()}")
    # multivolumefile names parts .0001; 7-Zip expects .001 - rename
    for p in sorted(OUT.glob(base.name + ".*")):
        num = p.suffix.lstrip(".")
        if num.isdigit() and len(num) != 3:
            p.rename(p.with_suffix(f".{int(num):03d}"))
    parts = sorted(OUT.glob(base.name + ".*"))
    lines = []
    for p in parts:
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 24), b""):
                h.update(chunk)
        lines.append(f"{h.hexdigest()}  {p.name}")
        print(f"{p.name}  {p.stat().st_size / 2**30:.2f} GB")
    (OUT / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
