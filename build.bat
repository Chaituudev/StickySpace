
@echo off
title StickySpace EXE Builder

echo ======================================
echo       BUILDING STICKYSPACE
echo ======================================

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found.
    pause
    exit /b 1
)

if not exist "assets\stickyspace.ico" (
    echo ERROR: Icon not found at assets\stickyspace.ico
    pause
    exit /b 1
)

echo.
echo Checking PyInstaller...

".venv\Scripts\python.exe" -m PyInstaller --version

echo.
echo Building StickySpace...

".venv\Scripts\python.exe" -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onefile ^
    --windowed ^
    --name StickySpace ^
    --icon "assets\stickyspace.ico" ^
    --add-data "assets\stickyspace.ico;assets" ^
    main.py

if errorlevel 1 (
    echo.
    echo BUILD FAILED!
    pause
    exit /b 1
)

echo.
echo ======================================
echo          BUILD SUCCESSFUL
echo ======================================
echo.
echo Your EXE is located at:
echo dist\StickySpace.exe
echo.

pause
