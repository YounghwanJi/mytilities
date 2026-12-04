@echo off
setlocal
chcp 65001 > nul
cd /d "%~dp0"

set "VENV_DIR=.venv"
set "VENV_PYTHON=%VENV_DIR%\Scripts\python.exe"

if exist "%VENV_PYTHON%" goto :run

echo [Setup] Creating Python virtual environment...
python -m venv "%VENV_DIR%"
if errorlevel 1 (
    echo [Error] Failed to run Python. Ensure Python is installed and configured in PATH/pyenv.
    pause
    exit /b 1
)

echo [Setup] Installing dependencies...
"%VENV_PYTHON%" -m pip install --upgrade pip > nul
"%VENV_PYTHON%" -m pip install -r requirements.txt
if errorlevel 1 (
    echo [Error] Failed to install dependencies.
    pause
    exit /b 1
)

:run
"%VENV_PYTHON%" main.py
if errorlevel 1 (
    echo.
    echo [Error] Application exited with an error.
    pause
    exit /b 1
)
