@echo off
echo ============================================
echo   MarkItDown GUI - Build Installer
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    pause
    exit /b 1
)

REM Install dependencies
echo [1/4] Installing dependencies...
pip install customtkinter markitdown[all] PyInstaller >nul 2>&1
if errorlevel 1 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)
echo Done.

REM Clean old builds
echo [2/4] Cleaning old builds...
if exist "dist" rmdir /s /q "dist"
if exist "build" rmdir /s /q "build"
if exist "markitdown_gui.spec" del /q "markitdown_gui.spec"
echo Done.

REM Build standalone .exe
echo [3/4] Building standalone .exe with PyInstaller...
pyinstaller --onefile --windowed ^
    --name "MarkItDown" ^
    --add-data "markitdown_gui.py;." ^
    --hidden-import markitdown ^
    --hidden-import markitdown.converters ^
    --hidden-import customtkinter ^
    markitdown_gui.py
if errorlevel 1 (
    echo ERROR: PyInstaller build failed.
    pause
    exit /b 1
)
echo Done.

echo.
echo ============================================
echo   Build Complete!
echo ============================================
echo.
echo Standalone EXE: dist\MarkItDown.exe
echo.
echo To create a full installer (setup.exe):
echo   1. Install Inno Setup: https://jrsoftware.org/isdl.php
echo   2. Run: create_setup.bat
echo.
pause
