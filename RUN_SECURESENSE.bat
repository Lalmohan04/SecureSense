@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo       SecureSense Demo Launcher
echo ========================================
echo.

if not exist ".env" (
    echo ERROR: .env file is missing.
    echo Keep the demo .env alongside this launcher.
    pause
    exit /b 1
)

echo Clearing any previous SecureSense servers...
powershell -NoProfile -Command "$me=$PID; Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $me -and $_.CommandLine -match '(apps\.api\.main|apps/dashboard/app\.py|SecureSense (API|Dashboard))' -and ($_.Name -in @('python.exe','pythonw.exe','uvicorn.exe','streamlit.exe','cmd.exe')) } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; Start-Sleep -Milliseconds 1000; Write-Host 'Previous servers stopped.'"

if exist ".venv\Scripts\python.exe" goto venv_ready

echo Locating Python 3.11+
set "PY_CMD="
where py >nul 2>&1
if errorlevel 1 goto try_python
py -3.11 -c "import sys" >nul 2>&1
if errorlevel 1 goto try_python
set "PY_CMD=py -3.11"
goto create_venv

:try_python
where python >nul 2>&1
if errorlevel 1 goto no_python
python -c "import sys; assert sys.version_info >= (3, 11)" >nul 2>&1
if errorlevel 1 goto no_python
set "PY_CMD=python"

:create_venv
echo Creating Python virtual environment with %PY_CMD%...
%PY_CMD% -m venv .venv
if errorlevel 1 goto failed
if not exist ".venv\Scripts\python.exe" goto failed

:venv_ready
echo Installing or checking project dependencies...
call ".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto failed

if exist "requirements.txt" (
    call ".venv\Scripts\python.exe" -m pip install -r requirements.txt
) else (
    call ".venv\Scripts\python.exe" -m pip install -e .
)
if errorlevel 1 goto failed

REM The project uses a src/ layout, so it must also be installed editable.
call ".venv\Scripts\python.exe" -m pip install -e .
if errorlevel 1 goto failed

echo.
echo Starting SecureSense API...
start "SecureSense API" cmd /k "cd /d "%~dp0" && call ".venv\Scripts\python.exe" -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8000"

echo Starting SecureSense Dashboard...
start "SecureSense Dashboard" cmd /k "cd /d "%~dp0" && call ".venv\Scripts\python.exe" -m streamlit run apps/dashboard/app.py --server.headless true"

echo Waiting for both services to become ready...
set /a READY_TRIES=0

:wait_ready
set /a READY_TRIES+=1
powershell -NoProfile -Command "try { if ((Invoke-WebRequest 'http://127.0.0.1:8000/health' -UseBasicParsing -TimeoutSec 2).StatusCode -eq 200 -and (Invoke-WebRequest 'http://127.0.0.1:8501/_stcore/health' -UseBasicParsing -TimeoutSec 2).StatusCode -eq 200) { exit 0 } } catch { exit 1 }"
if not errorlevel 1 goto ready
if %READY_TRIES% GEQ 40 goto ready_timeout
ping -n 2 127.0.0.1 >nul
goto wait_ready

:ready_timeout
echo Warning: services did not report ready within 40 seconds.
echo Check the two SecureSense terminal windows; then refresh the dashboard.

:ready
start "" "http://localhost:8501"

echo.
echo SecureSense is running.
echo Dashboard: http://localhost:8501
echo API docs:  http://127.0.0.1:8000/docs
echo Keep both terminal windows open while using the demo.
pause
exit /b 0

:no_python
echo ERROR: Python 3.11+ was not found on PATH.
echo Install Python 3.11 from https://www.python.org/downloads/
echo and tick "Add Python to PATH" during installation.
pause
exit /b 1

:failed
echo.
echo Setup failed. Check the error above.
echo Confirm Python 3.11 and internet access are available.
pause
exit /b 1
