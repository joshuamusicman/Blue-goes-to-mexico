@echo off
title Building Red_Box_Run.exe (Single-File Executable)
cd /d "%~dp0"

echo ==================================================
echo   Red Box Run: Border Crossing - EXE Builder
echo ==================================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    set PYCMD=py -3
) else (
    set PYCMD=python
)

echo Using Python:
%PYCMD% --version
echo.

echo [1/3] Checking pygame (using pygame-ce for Python 3.14 compatibility)...
%PYCMD% -c "import pygame" >nul 2>nul
if %errorlevel% neq 0 (
    echo Installing pygame-ce...
    %PYCMD% -m pip install pygame-ce
    if %errorlevel% neq 0 (
        echo ERROR: Could not install pygame-ce.
        pause
        exit /b 1
    )
) else (
    echo pygame is already installed!
)

echo.
echo [2/3] Checking numpy and pyinstaller...
%PYCMD% -c "import numpy" >nul 2>nul
if %errorlevel% neq 0 (
    %PYCMD% -m pip install numpy
)
%PYCMD% -m PyInstaller --version >nul 2>nul
if %errorlevel% neq 0 (
    %PYCMD% -m pip install pyinstaller
    if %errorlevel% neq 0 (
        echo ERROR: Could not install PyInstaller.
        pause
        exit /b 1
    )
)

echo.
echo [3/3] Compiling standalone single-file Red_Box_Run.exe...
%PYCMD% -m PyInstaller --clean --noconfirm Red_Box_Run.spec
if %errorlevel% neq 0 (
    echo.
    echo ERROR: PyInstaller build failed.
    pause
    exit /b 1
)

echo.
echo ==================================================
echo   BUILD COMPLETE!
echo   Your shareable single-file game is ready at:
echo       dist\Red_Box_Run.exe
echo ==================================================
echo.
start "" explorer "%~dp0dist"
pause
