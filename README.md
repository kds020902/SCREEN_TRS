# Screen Translator · 화면 번역

**화면 영역을 마우스로 지정하면 영어·일본어·러시아어 글자를 계속 감시하고, 한국어 번역을 별도 자막 창에 표시하는 Windows 프로그램입니다.**

만화와 애니를 나누지 않습니다. **「영역 지정 후 지속 번역」(F8)** 하나로 사용합니다. 화면에 보이는 글자가 대상이며, 음성 인식·영상 재생·원본 말풍선 덮어쓰기는 지원하지 않습니다.

## 다운로드와 첫 실행

**[다운로드·압축 해제 안내](docs/DOWNLOAD.md)** · **[자세한 사용법과 문제 해결](USAGE.md)**

[다운로드 페이지 소스](docs/index.html) · [GitHub 저장소](https://github.com/kds020902/SCREEN_TRS)

GitHub Pages 주소는 `https://kds020902.github.io/SCREEN_TRS/`이며 Pages 배포가 활성화되어야 열립니다. 실행 파일은 소스의 **Code → Download ZIP**과 별도로 배포됩니다.

1. 배포용 압축을 풀고 `ScreenTranslator` **폴더 전체**를 보관합니다. `ScreenTranslator.exe`만 떼어 옮기면 실행되지 않습니다.
2. 프로그램을 실행하고 제어판의 **「DeepL 키 설정」**에서 본인의 API 키를 입력합니다.
3. 확인을 눌러 키를 확인·저장하고, OCR 모델 준비가 끝나면 다음 단계로 진행합니다.
4. 원문 언어를 고른 뒤 **「영역 지정 후 지속 번역」 또는 F8**을 누릅니다.
5. 한 모니터 안에서 자막 띠나 말풍선을 드래그합니다. 이후 같은 영역에서 글자가 바뀌면 다시 인식·번역합니다.

개발 폴더의 빌드 출력은 `dist/ScreenTranslator/ScreenTranslator.exe`입니다. **로컬 빌드가 존재하는 것과 GitHub에서 다운로드 가능한 것은 다릅니다.** 공개 파일·버전 정보는 다운로드 문서를 기준으로 확인하세요.

## 주요 기능

| 항목 | 내용 |
|---|---|
| 글자 인식 | 일본어: manga-ocr / 영어·러시아어: EasyOCR |
| 번역 | DeepL API를 통한 한국어 번역; 원문과 직전 대사 최대 3줄을 전송 |
| 지속 감시 | 기본 0.5초 간격으로 화면 변화를 확인; 영역이 안정되면 OCR·번역 |
| 반복 처리 감소 | 직전과 같은 원문은 건너뛰고, 같은 언어·문장의 번역 결과를 메모리에 캐시 |
| 자막 창 | 항상 위, 클릭 통과 잠금, 위치·크기·글자 크기·배경 불투명도 조절 |
| 대사 기록 | 원문·번역 보기, 클릭으로 번역 복사, 더블클릭으로 원문+번역 복사 |
| 화면 좌표 | 모니터별 배율·음수 좌표 처리; 한 번의 드래그는 한 모니터 안으로 제한 |

처리 시간은 모델 준비, 영역 크기, GPU·CPU, 인터넷과 DeepL 응답 시간에 따라 달라집니다. 0.5초는 **감시 간격**이며 번역 완료 시간을 보장하지 않습니다.

## 조작

| 버튼 / 키 | 동작 |
|---|---|
| 영역 지정 후 지속 번역 / **F8** | 감시할 영역을 새로 지정하고 지속 번역 시작 |
| **Esc** | 영역 지정 취소; 다시 시작하려면 F8로 지정 |
| 일시정지 / **F10** | 감시 일시정지 / 저장된 영역에서 다시 시작 |
| 자막 숨기기 / **F11** | 자막 창 숨기기·보이기. **번역 감시는 계속되므로 중지는 F10 사용** |
| 자막 잠금 | 클릭이 뒤 창으로 통과. 잠금을 풀면 이동·크기 조절 가능 |
| 원문 표시 | 자막 창의 원문 표시 전환 |
| 대사 기록 | 지난 대사 창 열기·닫기; 앱을 종료하면 기록 소멸 |

전역 단축키가 다른 프로그램과 충돌하면 제어판을 선택한 상태에서 단축키를 사용하거나 버튼을 누르세요. **F9 한 번 번역 기능은 제거되었습니다.**

## DeepL API 설정

DeepL 웹 번역기 로그인만으로 설정되는 것은 아닙니다. **DeepL API 계정의 키**가 필요합니다. [공식 시작 안내](https://developers.deepl.com/docs/getting-started/quickstart) · [키·인증 안내](https://developers.deepl.com/docs/getting-started/auth)

1. 제어판의 **「DeepL 키 설정」**을 누르고 마스킹된 입력 칸에 본인의 API 키를 붙여넣습니다.
2. **확인**을 누르면 DeepL 사용량을 조회해 키를 확인합니다. 확인에 실패하면 입력한 새 키는 저장하지 않고 기존 키를 유지합니다.
3. 확인에 성공하면 키를 암호화해 저장하며, 사용량 정보가 제공되는 경우 함께 표시합니다. 변경은 앱 재시작 없이 다음 새 번역 요청부터 적용됩니다.
4. 변경하려면 같은 버튼에서 새 키를 입력합니다. **빈칸으로 확인하면 앱 저장 키를 삭제**하며, 취소하면 변경하지 않습니다.

키는 실행 파일 옆의 `deepl_key.bin`에 **Windows DPAPI의 현재 사용자 범위로 암호화**해 저장합니다. 일반적으로 저장한 PC의 동일 Windows 사용자로 복호화할 수 있습니다. 다른 PC·계정에서는 키를 다시 입력하고, 암호화 파일도 다른 사람에게 보내지 마세요. 정확한 보호 범위와 로밍 환경의 예외는 [Microsoft DPAPI 설명](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata)을 참고하세요.

**선택 사항(고급):** 환경변수 `DEEPL_API_KEY`도 지원합니다. **복호화 가능한 앱 저장 키 → 환경변수** 순서로 사용합니다. 앱 키를 지워도 환경변수가 남아 있으면 그 키를 사용하므로, 감시 중지는 F10으로 조작하세요. 환경변수 변경은 앱·터미널을 새로 실행해야 반영됩니다.

키 배지는 사용 가능한 키의 출처를 표시하며, 시작할 때마다 DeepL 인증을 수행하지는 않습니다. 저장 시의 **사용량 조회 성공과 실제 번역 성공은 별도**입니다. 키와 `deepl_key.bin`을 GitHub·이슈·채팅·배포 압축에 넣지 마세요. 사용량과 요금은 본인의 DeepL API 계약을 따릅니다.

## 실행 환경과 저장 위치

- **Windows 64비트**용입니다. 개발 환경은 Windows, Python 3.13.3, RTX 3060 Ti입니다. 다른 환경의 속도·GPU 호환성은 별도 확인이 필요합니다.
- NVIDIA GPU와 호환 드라이버가 있으면 GPU 사용을 시도합니다. GPU를 사용할 수 없으면 CPU 경로를 사용하지만, 다른 PC에서의 실행은 별도 확인이 필요합니다.
- 인터넷과 유효한 DeepL API 키가 필요합니다. OCR은 로컬에서 처리하지만 **번역은 오프라인으로 동작하지 않습니다.**
- 쓰기 가능한 폴더에 압축을 푸세요. 개발·빌드 위치는 `D:\AI\screen-translator`이며, 받는 사람은 자신의 쓰기 가능한 경로를 사용할 수 있습니다.

| 파일·폴더 | 용도 |
|---|---|
| 실행 파일 옆의 `cache/` | 배포본 OCR 모델과 캐시 |
| 실행 파일 옆의 `settings.json` | 언어, 영역 좌표, 자막 창 위치·스타일 등 설정 |
| 실행 파일 옆의 `deepl_key.bin` | 앱 저장 키의 DPAPI 암호화 파일; 공유·배포에서 제외 |
| 소스 실행 시 프로젝트의 `cache/`, `settings.json` | 개발 실행의 모델·설정 |

이미 설정된 `HF_HOME`·`TORCH_HOME` 환경변수는 해당 라이브러리의 저장 위치를 바꿀 수 있습니다. Windows·GPU 드라이버 자체 캐시까지 이 프로그램이 제어하지는 않습니다.

캡처 이미지는 OCR에 메모리로 전달하며 앱 코드에서 이미지 파일로 저장하지 않습니다. **인식한 원문과 직전 대사는 DeepL로 전송**합니다. 번역 캐시·대사 기록은 앱 메모리에 있으며, 사용자가 복사한 문장은 Windows 클립보드로 전달됩니다.

## 알려진 한계와 검증 범위

- 만화는 **말풍선 하나**, 영상은 **자막 띠**처럼 작고 명확한 영역을 권장합니다. 여러 말풍선의 읽기 순서·복잡한 배경·작은 글자·장식체는 잘못 읽힐 수 있습니다.
- 현재 변화 감지는 글자만이 아니라 선택 영역의 영상 변화도 봅니다. **배경이 계속 움직이면 안정화 대기 때문에 번역이 늦거나 나오지 않을 수 있습니다.**
- 빈 화면에서도 OCR이 잘못된 글자를 생성할 수 있습니다. 자동 지우기는 OCR이 빈 결과를 반환하는 경우에 동작하며, 모든 화면에서 보장하지 않습니다.
- 창을 옮기거나 스크롤하면 영역은 자동으로 따라가지 않습니다. F8로 다시 지정하세요. 모니터를 가로지르는 드래그는 지원하지 않습니다.
- 보호된 영상·일부 전체 화면 환경은 캡처가 검거나 비어 있을 수 있습니다. DRM 우회 기능은 제공하지 않습니다.
- 캡처 제외 실패 경고가 나오면 자막 창을 영역 밖으로 이동하세요. 제어판과 기록 창도 영역 밖에 두는 편이 좋습니다.
- Qt의 100·125·150% 배율 시뮬레이션에서 테스트 창의 실제 캡처 픽셀 일치를 확인했습니다. **실제 혼합 배율 듀얼 모니터 검증은 남아 있습니다.**
- 일본어·영어·러시아어의 합성 문장 OCR과 GUI를 확인했습니다. **실제 DeepL 키를 사용한 종단 간 번역 검증은 별도 필요**하며, 실제 작품의 인식률·번역 품질·지연시간 수치는 아직 없습니다.

## 소스 실행과 빌드

소스를 내려받은 뒤 프로젝트 폴더에서 PowerShell을 실행합니다. 다음은 **현재 개발 환경의 버전을 기준으로 한 설치 예시**입니다. 새 환경 전체에 대한 설치 검증이나 모든 전이 의존성의 잠금 파일을 의미하지는 않습니다.

```powershell
# 설치 다운로드와 임시 작업도 프로젝트 폴더에 둡니다.
$env:PIP_CACHE_DIR = Join-Path $PWD 'cache\pip'
$env:TEMP = Join-Path $PWD 'cache\tmp'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null

py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu126
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

최초 OCR 사용 시 필요한 모델이 `cache/`에 다운로드됩니다. 배포본 모델을 재사용하려면 배포 폴더의 `cache/` 전체를 소스 프로젝트 옆에 복사할 수 있습니다. 위 CUDA 휠과 맞지 않는 PC는 [PyTorch 공식 설치 안내](https://pytorch.org/get-started/locally/)에서 환경에 맞는 구성을 선택하세요.

```powershell
# 좌표·오류 처리 테스트와 worker 테스트는 별도 프로세스로 실행합니다.
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_coordinates.py -v
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_region.py -v
.\.venv\Scripts\python.exe tests\test_worker.py

# GUI 테스트: 데스크톱이 필요하며 OCR 모델 준비가 시작될 수 있습니다.
.\.venv\Scripts\python.exe tests\test_ux.py

# 모델이 준비된 상태에서 one-folder exe 빌드
.\.venv\Scripts\python.exe build_exe.py

# 빌드와 배포 문서·라이선스를 준비한 뒤 분할 압축 및 해시 생성
.\.venv\Scripts\python.exe make_release.py v0.1.0
```

빌드는 `dist/ScreenTranslator/`와 모델 복사본을 만듭니다. 배포 전에는 [다운로드 안내](docs/DOWNLOAD.md)에 따라 라이선스·사용 안내와 개인 `settings.json`·`deepl_key.bin` 제외를 확인하고, **프로그램 버전의 소스와 배포본을 함께 연결**하세요.

분할 압축 결과와 `SHA256SUMS.txt`는 `release/`에 만들어집니다. 버전 인자는 배포자가 정하는 값이며, 위 명령이 GitHub에 업로드하거나 릴리스를 게시하지는 않습니다. 배포 폴더에는 해당 버전의 LICENSE·외부 구성요소 고지·오프라인 사용 안내가 함께 있어야 합니다.

## 프로젝트 구조

| 경로 | 역할 |
|---|---|
| `run.py` | 프로그램 실행 진입점 |
| `st/app.py`, `st/overlay.py`, `st/history.py` | 제어판·자막 창·대사 기록 |
| `st/hotkeys.py` | Windows 전역 단축키 |
| `st/region.py`, `st/coordinates.py`, `st/winapi.py` | 영역 선택, 물리 좌표와 Windows API 처리 |
| `st/engines.py`, `st/worker.py` | 캡처·OCR·번역과 백그라운드 지속 감시 |
| `st/config.py` | 모델·설정 경로 |
| `st/secret.py` | 앱에서 입력한 DeepL 키의 DPAPI 암호화 저장·읽기·삭제 |
| `build_exe.py`, `make_release.py` | exe 빌드·분할 압축·해시 생성 |
| `docs/index.html`, `docs/DOWNLOAD.md`, `docs/사용법.txt` | 다운로드 페이지·상세 안내·배포본 오프라인 안내 |
| `tests/` | 좌표·worker·GUI·OCR 확인 코드 |

## 라이선스와 문제 제보

이용·재배포 조건은 [LICENSE](LICENSE), 외부 라이브러리·OCR 모델의 고지는 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)를 확인하세요. 외부 구성요소 전체가 프로젝트 코드와 같은 라이선스인 것은 아닙니다.

문제를 제보할 때는 **배포 버전, Windows 버전, 원문 언어, GPU, 모니터 배율, 수행 순서, 오류 문구**를 적어 주세요. API 키와 개인 화면은 제외하고, 공개 가능한 테스트 이미지로 재현해 주세요.
