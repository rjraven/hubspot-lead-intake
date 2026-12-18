@echo off
rem Part 1 runs the automated tests. Part 2 checks your real HubSpot account (read only).
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
if not exist logs mkdir logs
if not exist .venv\Scripts\python.exe (
    echo Setting up Python, first time only. Please wait...
    python -m venv .venv
)
if not exist .venv\Scripts\python.exe (
    echo Python was not found. Install it from https://www.python.org
    pause
    exit /b 1
)
echo Running the tests. Please wait...
call :steps > logs\last-tests.txt 2>&1
type logs\last-tests.txt
pause
exit /b

:steps
set PY=.venv\Scripts\python.exe
%PY% -m pip install -q --disable-pip-version-check -r requirements-dev.txt
if errorlevel 1 exit /b 1
echo === Part 1: automated tests ===
%PY% -m pytest -v
echo.
echo === Part 2: live check of your HubSpot account ===
%PY% src\check.py
if errorlevel 1 exit /b 1
%PY% src\check.py --after
exit /b
