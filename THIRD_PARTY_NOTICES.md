# 프로젝트 라이선스와 외부 구성요소 고지

Copyright (c) 2026 kds020902 and contributors.

이 프로젝트에서 직접 작성한 코드와 문서는 **GPL-3.0-only**로 제공합니다. [LICENSE](LICENSE)는 변경하지 않은 GNU GPL version 3 전문입니다. 외부 구성요소를 이 문서로 GPL로 다시 허가하지 않습니다. 프로그램은 해당 라이선스가 정하는 범위에서 보증 없이 제공됩니다.

소스: <https://github.com/kds020902/SCREEN_TRS>

## 설치된 주요 구성요소

설치 패키지 메타데이터와 공식 고지를 확인한 목록입니다. **정확한 복합 조건·저작권·예외는 `licenses/third-party/`의 원문을 우선** 확인하세요. [패키지 목록](licenses/package-inventory.json)은 빌드 도구를 포함한 환경 목록으로, 모두 exe에 들어간다는 의미는 아닙니다.

| 구성요소 | 설치 버전 / 고지 | 공식 출처 |
|---|---|---|
| PyQt6 | 6.12.1 / GPL-3.0-only, 별도 상용 라이선스 가능 | <https://www.riverbankcomputing.com/software/pyqt/intro/> |
| Qt (PyQt6-Qt6 wheel) | 6.12.1 / LGPL v3, 모듈별 조건은 원문 참조 | <https://www.qt.io/licensing/open-source-lgpl-obligations> |
| PyQt6-sip | 설치 버전·개별 고지는 패키지 목록 참조 | <https://www.riverbankcomputing.com/software/sip/> |
| PyTorch / torchvision | 2.14.1+cu126 / 0.29.1+cu126; Apache·BSD·MIT 등 구성요소별 조건 | <https://github.com/pytorch/pytorch> · <https://github.com/pytorch/vision> |
| manga-ocr 코드 | 0.1.16 / Apache-2.0 | <https://github.com/kha-white/manga-ocr> |
| EasyOCR 코드 | 1.7.2 / Apache-2.0 | <https://github.com/JaidedAI/EasyOCR> |
| Transformers / Hugging Face Hub | 5.26.0 / 2.6.0; Apache-2.0 | <https://github.com/huggingface/transformers> · <https://github.com/huggingface/huggingface_hub> |
| DeepL Python SDK | 2.0.0 / MIT | <https://github.com/DeepLcom/deepl-python> |
| mss | 10.2.0 / MIT | <https://github.com/BoboTiG/python-mss> |
| Pillow / NumPy | 13.0.0 / 2.5.4; MIT-CMU / BSD·0BSD·MIT·Zlib·CC0 등 | <https://github.com/python-pillow/Pillow> · <https://github.com/numpy/numpy> |
| unidic-lite / UniDic 사전 | 1.0.8; 코드와 사전의 LICENSE·LICENSE.unidic 각각 참조 | <https://github.com/polm/unidic-lite> |
| PyInstaller | 6.22.3 / GPL v2-or-later 및 배포 예외; COPYING.txt 참조 | <https://pyinstaller.org/en/stable/license.html> |
| py7zr / multivolumefile | 빌드용 압축 도구; 버전·고지는 패키지 목록 참조 | <https://github.com/miurahr/py7zr> · <https://github.com/miurahr/multivolume> |

CUDA·cuDNN 등 GPU 런타임에는 NVIDIA와 공급자의 별도 조건이 적용될 수 있습니다. 프로젝트의 GPL이 해당 바이너리를 GPL로 재허가하지 않습니다. 실제 배포 DLL·wheel에 포함된 고지와 재배포 조건을 보존하세요.

## OCR 가중치·데이터

- **manga-ocr-base:** <https://huggingface.co/kha-white/manga-ocr-base>. 공식 모델 카드의 라이선스는 **Apache-2.0**입니다. 캐시된 리비전과 모델 카드 사본은 `licenses/models/`에 기록합니다.
- **EasyOCR:** `craft_mlt_25k.pth`, `english_g2.pth`, `cyrillic_g2.pth`를 사용합니다. 원출처는 설치된 EasyOCR `config.py`가 지정한 JaidedAI 공식 모델 릴리스이며, 코드 저장소의 Apache-2.0 고지를 함께 보존합니다. **각 가중치에 독립 라이선스 문구가 명시되어 있다는 뜻은 아닙니다. 코드 라이선스만으로 학습 데이터의 권리까지 확정하지 않습니다.** 포함 파일과 원출처는 `licenses/models/`를 참조하세요.
- 이 프로젝트는 OCR 학습용 만화·사진·데이터셋 원본을 배포하지 않습니다. 사용자가 캡처하는 작품과 번역 결과는 각 권리자·적용 조건을 따릅니다.

## DeepL 서비스와 데이터

DeepL API는 별도 외부 서비스입니다. 각 사용자가 자신의 API 계정·키를 사용하고 서비스 이용약관·요금·처리 조건을 따릅니다. OCR 이미지는 로컬에서 처리하지만 **인식한 원문과 직전 대사 최대 3줄**은 DeepL에 전송됩니다.

[인증 안내](https://developers.deepl.com/docs/getting-started/auth) · [API 시작 안내](https://developers.deepl.com/docs/getting-started/quickstart)

## exe 재배포 시 보존·제공할 것

1. `LICENSE`, 이 문서, `licenses/` 전체와 사용 안내를 배포 폴더에 넣습니다. 환경이 바뀌면 `collect_licenses.py`로 고지 목록을 다시 생성합니다.
2. exe와 **일치하는 버전의 소스·빌드 스크립트·의존성 정보**를 같은 GitHub Release에서 받을 수 있게 연결합니다. 최신 main만 가리키지 말고 배포 태그·커밋을 명시합니다.
3. GPL/LGPL 구성요소의 **해당 버전 Corresponding Source 및 필요한 빌드·수정·재결합 정보**도 해당 라이선스에 따라 제공할 수 있어야 합니다. 프로젝트 코드 공개와 원문·링크 보관만으로 모든 바이너리 배포 의무가 자동 충족되는 것은 아닙니다. 정확한 배포 구성의 소스 제공 방법을 릴리스 시 확인하세요.
4. 원저작권·라이선스·NOTICE·예외를 제거하지 않습니다. 수집된 고지 목록은 개별 파일의 권리·호환성을 모두 보증하는 별도 허가서가 아닙니다.

공식 전문: <https://www.gnu.org/licenses/gpl-3.0.html> · <https://www.gnu.org/licenses/lgpl-3.0.html>
