@echo off
rem Sends the sample leads to HubSpot and saves the result in logs\last-run.txt
cd /d "%~dp0"
if not exist logs mkdir logs
set PYTHONIOENCODING=utf-8
if not exist .venv\Scripts\python.exe (
    echo Setting up Python, first time only. Please wait...
    python -m venv .venv
)
if not exist .venv\Scripts\python.exe (
    echo Python was not found. Install it from https://www.python.org
    pause
    exit /b 1
)
echo Sending the leads. This takes 1 to 3 minutes. Please wait...
call :steps > logs\last-run.txt 2>&1
type logs\last-run.txt
echo.
echo Finished. You can close this window.
pause
exit /b

:steps
set PY=.venv\Scripts\python.exe
%PY% -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 exit /b 1
echo === 1. Read the CSV ===
%PY% src\leads.py
echo === 2. Check the HubSpot key and properties ===
%PY% src\check.py
if errorlevel 1 exit /b 1
echo === 3. Send the leads ===
%PY% src\main.py
echo === 4. Look for duplicates in HubSpot ===
rem HubSpot search needs a few seconds to see new records
ping -n 21 127.0.0.1 >nul
%PY% src\check.py --after
exit /b
