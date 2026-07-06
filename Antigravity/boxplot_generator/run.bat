@echo off
title Box Plot Generator Pro
echo =========================================
echo       BOX PLOT GENERATOR PRO - RUNNER
echo =========================================
echo.

cd /d "%~dp0"

:: Check if virtual environment exists
if not exist ".venv" (
    echo [INFO] Virtual environment not found. Setting it up...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Python not found or failed to create venv. Make sure Python is in your PATH.
        pause
        exit /b 1
    )
    echo [INFO] Installing required dependencies...
    .venv\Scripts\python -m pip install --upgrade pip
    .venv\Scripts\python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo [INFO] Starting the application...
echo.
.venv\Scripts\python src/main.py

if errorlevel 1 (
    echo.
    echo [ERROR] Application crashed. See error traceback above.
    pause
)
