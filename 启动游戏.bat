@echo off
title Battle City - Tank 1990

REM Switch to script directory
cd /d "%~dp0"

REM Check Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.8+
    echo Download: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM Check pygame
python -c "import pygame" >nul 2>nul
if %errorlevel% neq 0 (
    echo [INFO] Installing pygame...
    pip install pygame
    if %errorlevel% neq 0 (
        echo.
        echo [ERROR] Failed to install pygame. Run manually: pip install pygame
        echo.
        pause
        exit /b 1
    )
    echo.
    echo [OK] pygame installed!
    echo.
)

echo ==========================================
echo   Battle City - Starting game...
echo   P1: WASD + Space
echo   P2: Arrows + Left Click
echo ==========================================
echo.
python game.py 2>&1

echo.
echo ==========================================
echo   Game exited (code: %errorlevel%)
echo   If it crashed, check crash_log.txt
echo ==========================================
echo.
pause
