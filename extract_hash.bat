@echo off
echo.
echo ========================================
echo    PDF Hash Extractor - Windows
echo ========================================
echo.

if "%~1"=="" (
    echo Usage: extract_hash.bat ^<PDF_FILE^>
    echo Example: extract_hash.bat document.pdf
    echo.
    pause
    exit /b 1
)

if not exist "%~1" (
    echo Error: PDF file not found: %~1
    echo.
    pause
    exit /b 1
)

echo Extracting hash from: %~1
echo.

python pdf_hash_extractor.py "%~1" -o "%~n1_hash.txt"

echo.
echo Hash extraction completed!
echo Check the generated hash file: %~n1_hash.txt
echo.
pause
