@echo off
echo ============================================
echo   MarkItDown GUI - Full Installer Build
echo ============================================
echo.

REM Step 1: Build the .exe first
echo [Step 1] Building standalone .exe...
call build_installer.bat
if not exist "dist\MarkItDown.exe" (
    echo ERROR: dist\MarkItDown.exe not found. Build failed.
    pause
    exit /b 1
)
echo.

REM Step 2: Check for Inno Setup
echo [Step 2] Looking for Inno Setup...
set "ISCC="
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
) else if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
) else if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" (
    set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
)

if "%ISCC%"=="" (
    echo.
    echo Inno Setup not found. Download and install it:
    echo   https://jrsoftware.org/isdl.php
    echo.
    echo After installing, run this script again.
    echo.
    echo Your standalone EXE is ready:
    echo   dist\MarkItDown.exe
    echo.
    pause
    exit /b 0
)

echo Found: %ISCC%
echo.

REM Step 3: Compile the installer
echo [Step 3] Compiling Windows installer...
"%ISCC%" markitdown_setup.iss
if errorlevel 1 (
    echo ERROR: Inno Setup compilation failed.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   All Done!
echo ============================================
echo.
echo Standalone EXE:  dist\MarkItDown.exe
echo Setup Installer: installer_output\MarkItDown-Setup-v1.0.0.exe
echo.
echo You can now send the .exe or installer to anyone!
echo.
pause
