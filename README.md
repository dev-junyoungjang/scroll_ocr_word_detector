# scroll_ocr_word_detector

화면의 특정 영역을 OCR로 읽어서 원하는 텍스트를 자동으로 찾아주는 Windows 프로그램입니다.
스크롤하면서 텍스트를 검색하므로, 긴 문서나 목록에서 특정 단어를 찾을 때 유용합니다.

## 요구사항

- **Windows 10/11**
- **Tesseract OCR**

> Python 설치는 필요 없습니다. `scroll_ocr_word_detector.exe`가 독립 실행 파일입니다.

## 설치 방법

### 1. Tesseract OCR 설치

[Tesseract 다운로드 페이지](https://github.com/UB-Mannheim/tesseract/wiki)에서 Windows용 설치파일을 다운로드하여 설치합니다.

설치 시 주의사항:
- 설치 경로는 기본값(`C:\Program Files\Tesseract-OCR`) 유지
- **Additional language data** 선택 화면에서 **Korean** 체크 (한국어 인식이 필요한 경우)

### 2. 프로그램 실행

`scroll_ocr_word_detector.exe`를 더블클릭하여 실행합니다.

> `setup.bat`를 먼저 실행하면 Tesseract OCR 설치 여부를 확인할 수 있습니다.

## 사용 방법

1. 프로그램을 실행하면 검색할 텍스트를 입력합니다.
2. OCR 언어, 스크롤 양, 최대 스크롤 횟수 등을 설정합니다 (엔터를 누르면 기본값 사용).
3. 화면에 반투명 오버레이가 나타나면 마우스로 드래그하여 검색할 영역을 선택합니다.
4. 프로그램이 선택한 영역을 스크롤하면서 OCR로 텍스트를 인식하고, 입력한 텍스트를 찾으면 알려줍니다.

## 설정 옵션

| 옵션 | 기본값 | 설명 |
|------|--------|------|
| OCR language | `eng+kor` | OCR 인식 언어 (영어+한국어) |
| Scroll amount | `-1` | 스크롤 양 (음수 = 아래로) |
| Max scrolls | `500` | 최대 스크롤 횟수 |
| Delay | `0.3` | 스크롤 간 대기 시간(초) |
| Threshold | `0.8` | 텍스트 유사도 기준 (0.0~1.0) |
| Debug | `N` | 매 스크롤마다 OCR 결과 출력 여부 |

## 배포 파일 목록

| 파일 | 설명 |
|------|------|
| `scroll_ocr_word_detector.exe` | 프로그램 실행 파일 (Python 불필요) |
| `setup.bat` | Tesseract OCR 설치 확인 스크립트 |
| `README.md` | 이 문서 |
