@echo off
chcp 65001 >nul
echo.
echo ╔══════════════════════════════════════════════╗
echo ║  네이버 블로그 자동 포스팅 - 설치 스크립트  ║
echo ╚══════════════════════════════════════════════╝
echo.

echo [1/4] Python 패키지 설치 중...
pip install openai anthropic selenium pyperclip
echo.

echo [2/4] ChromeDriver 자동 설치 중...
pip install chromedriver-autoinstaller
echo.

echo [3/4] ChromeDriver 설정 중...
python -c "import chromedriver_autoinstaller; chromedriver_autoinstaller.install()"
echo.

echo [4/4] 설치 완료!
echo.
echo ────────────────────────────────────────────────
echo  사용 방법:
echo  1. blog_auto.py 를 더블클릭하거나
echo  2. 터미널에서 python blog_auto.py 실행
echo ────────────────────────────────────────────────
echo.
pause
