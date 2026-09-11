@echo off
setlocal
cd /d "%~dp0.."

if exist ".venv\Scripts\python.exe" (
    set "METRO_PY=%CD%\.venv\Scripts\python.exe"
) else (
    set "METRO_PY=python"
)

set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
echo Starting Metro Agent API on http://127.0.0.1:8000
"%METRO_PY%" -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000
if errorlevel 1 (
    echo.
    echo API stopped with an error. Check the message above.
    pause
)
