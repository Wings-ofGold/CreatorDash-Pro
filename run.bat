@echo off
setlocal
cd /d "%~dp0"
title CreatorDash Pro

rem --- Find Python (the "py" launcher first, then plain "python") ---
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
    echo.
    echo  Python 3.9+ was not found.
    echo  Install it from https://www.python.org/downloads/
    echo  and tick "Add python.exe to PATH" during setup.
    echo.
    pause
    exit /b 1
)

rem --- First run: create a private virtual environment + install packages ---
if not exist "venv\Scripts\python.exe" (
    echo Setting up CreatorDash Pro for the first time, please wait...
    %PY% -m venv venv || goto :fail
    "venv\Scripts\python.exe" -m pip install --upgrade pip >nul
    "venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :fail
)

rem --- Start the app (it opens your browser automatically) ---
"venv\Scripts\python.exe" app.py
exit /b 0

:fail
echo.
echo  Setup failed. Check your internet connection and try again.
rd /s /q venv >nul 2>nul
pause
exit /b 1
