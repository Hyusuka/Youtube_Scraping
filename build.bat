@echo off
echo ============================================
echo   YT Comment Scraper - Build Script
echo ============================================
echo.

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo [*] Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo [!] No virtual environment found.
    echo [*] Using system Python...
)

echo.
echo [*] Installing/updating dependencies...
pip install -r requirements.txt
echo.

echo [*] Building .exe with PyInstaller...
echo.

pyinstaller --noconfirm ^
    --onefile ^
    --windowed ^
    --name "YTCommentScraper" ^
    --add-data "assets;assets" ^
    --hidden-import "customtkinter" ^
    --hidden-import "google.auth" ^
    --hidden-import "google.auth.transport" ^
    --hidden-import "google.auth.transport.requests" ^
    --hidden-import "googleapiclient" ^
    --hidden-import "googleapiclient.discovery" ^
    --hidden-import "googleapiclient.errors" ^
    --hidden-import "openpyxl" ^
    --hidden-import "PIL" ^
    --collect-all "customtkinter" ^
    --collect-all "google_api_python_client" ^
    main.py

echo.
if exist "dist\YTCommentScraper.exe" (
    echo ============================================
    echo   BUILD SUCCESSFUL!
    echo   Output: dist\YTCommentScraper.exe
    echo ============================================
    echo.
    echo [*] File size:
    for %%A in ("dist\YTCommentScraper.exe") do echo     %%~zA bytes
) else (
    echo ============================================
    echo   BUILD FAILED!
    echo   Check the error messages above.
    echo ============================================
)

echo.
pause
