# Screen Translator

마우스로 드래그해 지정한 화면 영역의 글자를 실시간으로 인식(OCR)하고, DeepL로 번역해 **클릭이 통과되는 투명 자막 창**에 띄워 주는 Windows 데스크톱 도구입니다.

- **지원 언어 (3종 → 한국어):** 일본어(세로쓰기·후리가나 포함) · 영어 · 러시아어
- **다운로드 페이지:** [https://kds020902.github.io/SCREEN_TRS/](https://kds020902.github.io/SCREEN_TRS/) ([docs/index.html](docs/index.html))
- **상세 다운로드 및 설치 안내:** [docs/DOWNLOAD.md](docs/DOWNLOAD.md)

---

## 스크린샷

> 📸 실제 실행 화면을 캡처해 아래 경로에 넣으면 자동으로 표시됩니다.
>
> | 제어판 & 투명 자막 오버레이 | 지난 대사 기록 창 |
> |---|---|
> | `docs/screenshots/main_overlay.png` *(예정)* | `docs/screenshots/history_window.png` *(예정)* |
>
> <!-- 이미지 추가 후 아래 주석을 해제하세요
> ![제어판과 자막 오버레이](docs/screenshots/main_overlay.png)
> ![지난 대사 기록 창](docs/screenshots/history_window.png)
> -->

---

## 주요 기능

| 기능 | 설명 |
|---|---|
| **3개 언어 로컬 GPU OCR** | 일본어 세로쓰기·후리가나는 `manga-ocr`, 영어·러시아어는 `EasyOCR`로 로컬 GPU(CUDA)에서 빠르게 인식합니다 |
| **문맥 반영 DeepL 번역** | 직전 대사 3줄을 문맥으로 넘기고, 같은 문장은 캐시해 중복 호출과 깜빡임을 줄입니다 |
| **단일 지속 번역 흐름 (`F8`)** | 영역을 한 번 드래그하면 화면 글자가 바뀌어 멈출 때마다 자동 번역하고, 글자가 사라지면 자막도 지웁니다 |
| **캡처 제외 투명 자막 창** | Windows `WDA_EXCLUDEFROMCAPTURE`로 자막 창이 자기 자신을 다시 읽지 않으며, 잠금 시 클릭이 아래 창으로 통과됩니다 |
| **자막 커스터마이징** | 드래그 이동, 우하단 모서리 크기 조절, 배경 투명도 슬라이더(15~98%), 글자 크기 조절, 원문 표시 토글 |
| **지난 대사 기록 창** | 지나간 대사를 시간순으로 보관하며 클릭(번역 복사) · 더블클릭(원문+번역 복사)을 지원합니다 |
| **배율 · 다중 모니터 대응** | 100·125·150% DPI 배율과 멀티 모니터 환경에서 정확한 물리 좌표로 캡처합니다 |

---

## 빠른 시작

### 1. 실행 파일(exe)로 사용하기
1. [최신 릴리스](https://github.com/kds020902/SCREEN_TRS/releases/latest)에서 분할 압축 파일을 내려받아 7-Zip으로 압축을 풉니다. *(자세한 방법: [docs/DOWNLOAD.md](docs/DOWNLOAD.md))*
2. [DeepL API Free](https://www.deepl.com/ko/pro-api)(월 50만 자 무료) 키를 발급받아 Windows 환경변수 `DEEPL_API_KEY`에 등록합니다.
   ```powershell
   [Environment]::SetEnvironmentVariable("DEEPL_API_KEY", "여기에_본인_키_입력", "User")
   ```
3. `ScreenTranslator.exe`를 실행합니다. *(환경변수 등록 후 새로 실행해야 키가 반영됩니다.)*

> ⚠️ **보안 주의:** `DEEPL_API_KEY`는 본인 PC 환경변수에만 보관하고, 폴더를 다른 사람에게 공유할 때는 `settings.json`을 삭제하세요.

### 2. 소스 코드에서 실행하기 (개발자용)
```powershell
git clone https://github.com/kds020902/SCREEN_TRS.git
cd SCREEN_TRS
.\.venv\Scripts\python run.py
```
모든 패키지(`.venv`), OCR 모델(`cache/`), 설정(`settings.json`)은 프로젝트 폴더 내부에만 저장됩니다.

---

## 사용법 & 단축키

전역 단축키는 다른 창(브라우저·뷰어·동영상 플레이어)이 활성화되어 있어도 동작합니다.

| 버튼 / 단축키 | 동작 |
|---|---|
| **영역 지정 후 지속 번역 (`F8`)** | 화면에서 번역할 영역을 드래그하면 계속 감시하며 글자가 바뀔 때마다 자동 번역 |
| **일시정지 / 다시 시작 (`F10`)** | 현재 영역 감시를 잠시 멈추거나 재개 |
| **자막 숨기기 / 보이기 (`F11`)** | 투명 자막 창을 즉시 숨기거나 다시 표시 |
| **자막 잠금 (클릭 통과)** | 잠그면 자막 창 위를 클릭해도 아래 창이 조작됨 / 풀면 이동·크기·휠 글자 크기 조절 가능 |
| **원문 표시 / 숨김** | 번역문 위에 인식된 원문을 함께 표시할지 전환 |
| **대사 기록** | 지난 대사 기록 창 열기/닫기 (클릭: 번역 복사, 더블클릭: 원문+번역 복사) |
| **배경 투명도 / 글자 크기** | 슬라이더(15~98%)와 `-/+` 버튼으로 실시간 조절 |

---

## 프로젝트 구조

```text
SCREEN_TRS/
├─ run.py              # 프로그램 진입점
├─ build_exe.py        # PyInstaller exe 빌드 스크립트
├─ st/
│  ├─ app.py           # 제어판 UI, 단축키·기록 창·설정 연결
│  ├─ overlay.py       # 투명 자막 창 (캡처 제외, 클릭 통과, 크기/투명도/글자 크기)
│  ├─ history.py       # 지난 대사 기록 창 (클립보드 복사, 캡처 제외)
│  ├─ hotkeys.py       # Windows 전역 단축키 (RegisterHotKey + Qt 네이티브 필터)
│  ├─ region.py        # 모니터별 영역 드래그 선택기
│  ├─ coordinates.py   # DPI 배율·물리 좌표 변환 및 경계 검증
│  ├─ engines.py       # mss 캡처, manga-ocr / EasyOCR(GPU), DeepL API + 캐시
│  ├─ worker.py        # 백그라운드 감시·변화 감지·지연 결과 차단 파이프라인
│  ├─ winapi.py        # Win32 모니터 영역 조회 및 캡처 제외 API 래퍼
│  └─ config.py        # 폴더 내 설정(settings.json) 및 모델 캐시 경로 관리
├─ docs/
│  ├─ index.html       # GitHub Pages용 다운로드 페이지
│  ├─ DOWNLOAD.md      # 상세 다운로드·설치·문제 해결 가이드
│  └─ 사용법.txt        # exe 배포 폴더 동봉용 오프라인 빠른 안내서
└─ tests/              # 좌표, 파이프라인, UX, OCR 테스트
```

---

## 알아둘 한계

- **DRM 보호 영상:** 넷플릭스·라프텔 등 DRM 스트리밍은 캡처 시 검은 화면이 나올 수 있습니다. 브라우저 설정에서 **하드웨어 가속**을 끄고 재시작하면 해결되는 경우가 많습니다.
- **단일 모니터 영역 지정:** 혼합 배율(DPI) 좌표 오차를 막기 위해 영역은 한 모니터 안에서만 지정할 수 있습니다.
- **복수 말풍선:** 한 영역 안에 말풍선이 여러 개 겹치면 읽기 순서가 섞일 수 있으므로, 대사 영역 위주로 지정하는 것을 권장합니다.
- **OS 요구사항:** 자막 창 캡처 제외 기능은 Windows 10 (2004) 이상에서 지원됩니다.

---

## 라이선스

이 프로젝트의 소스 코드는 **[GPL-3.0](LICENSE)** 라이선스를 따릅니다.  
포함된 서드파티 라이브러리(PyQt6, PyTorch, manga-ocr, EasyOCR 등)와 외부 번역 서비스(DeepL API)는 각 원저작자의 라이선스 및 이용약관을 따릅니다. 자세한 고지는 [LICENSE](LICENSE)를 참고하세요.
