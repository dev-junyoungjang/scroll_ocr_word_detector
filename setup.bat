@echo off
chcp 65001 >nul
echo ============================================
echo   scroll_ocr_word_detector 설치 스크립트
echo ============================================
echo.

:: Tesseract OCR 확인
echo [1/1] Tesseract OCR 확인 중...
if exist "C:\Program Files\Tesseract-OCR\tesseract.exe" (
    echo Tesseract OCR가 이미 설치되어 있습니다.
) else (
    echo [경고] Tesseract OCR가 설치되어 있지 않습니다.
    echo 아래 링크에서 Windows 설치파일을 다운로드하여 설치해주세요:
    echo https://github.com/UB-Mannheim/tesseract/wiki
    echo.
    echo 설치 시 주의사항:
    echo   - 설치 경로: C:\Program Files\Tesseract-OCR (기본값 유지)
    echo   - Additional language data 선택 화면에서 "Korean" 체크
)
echo.

echo ============================================
echo   설치 완료!
echo ============================================
echo.
echo Tesseract OCR 설치 후 scroll_ocr_word_detector.exe를 실행하세요.
echo.
pause
