"""Preserve license/notice files from the actual build environment (a superset of runtime packages)."""
from __future__ import annotations

import hashlib
import importlib.metadata as metadata
import json
import re
import shutil
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent


def download(url: str, destination: Path) -> None:
    request = Request(url, headers={"User-Agent": "ScreenTranslator-license-collector/1.0"})
    with urlopen(request, timeout=30) as response:
        content = response.read()
    if destination.name == 'LICENSE':
        assert b'GNU GENERAL PUBLIC LICENSE' in content and b'END OF TERMS AND CONDITIONS' in content
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)


def main():
    download('https://www.gnu.org/licenses/gpl-3.0.txt', ROOT / 'LICENSE')
    download('https://www.gnu.org/licenses/lgpl-3.0.txt', ROOT / 'licenses' / 'LGPL-3.0.txt')
    inventory = []
    for dist in metadata.distributions():
        name = dist.metadata.get('Name', 'unknown')
        directory = re.sub(r'[^A-Za-z0-9._+-]', '_', name + '-' + dist.version)
        saved = []
        for entry in dist.files or []:
            path = Path(str(entry))
            if '..' in path.parts or path.is_absolute():
                continue
            if not re.match(r'(?i)^(licen[sc]e|copying|notice|authors)([._-].*)?$', path.name):
                continue
            source = Path(dist.locate_file(entry))
            if not source.is_file():
                continue
            target = ROOT / 'licenses' / 'third-party' / directory / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            saved.append(target.relative_to(ROOT).as_posix())
        license_field = dist.metadata.get('License', '')
        if not saved and len(license_field) > 150:
            target = ROOT / 'licenses' / 'third-party' / directory / 'LICENSE.metadata.txt'
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(license_field, encoding='utf-8')
            saved.append(target.relative_to(ROOT).as_posix())
        inventory.append({'name': name, 'version': dist.version,
                          'license_expression': dist.metadata.get('License-Expression'),
                          'license_metadata_summary': license_field[:180],
                          'project_urls': dist.metadata.get_all('Project-URL', []),
                          'home_page': dist.metadata.get('Home-page'), 'notice_files': saved})
    inventory.sort(key=lambda row: row['name'].casefold())
    (ROOT / 'licenses' / 'package-inventory.json').write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'distributions': len(inventory), 'preserved_notice_files': sum(len(r['notice_files']) for r in inventory),
                      'gpl_sha256': hashlib.sha256((ROOT/'LICENSE').read_bytes()).hexdigest()}))


if __name__ == '__main__':
    main()
