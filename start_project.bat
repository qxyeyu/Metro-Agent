@echo off
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    set "METRO_PY=.venv\Scripts\python.exe"
) else (
    set "METRO_PY=python"
)

set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

if not exist "data\processed\chroma\chroma.sqlite3" (
    echo Knowledge index not found. Building it from data\raw...
    "%METRO_PY%" scripts\ingest_knowledge.py
    if errorlevel 1 (
        echo Knowledge ingestion failed. Check dependencies and documents in data\raw.
        exit /b 1
    )
)

rem Use helper batch files to avoid nested START/CMD quoting issues on Windows.
start "Metro Agent API" /D "%~dp0" cmd /k call "%~dp0scripts\run_api.bat"
start "Metro Agent UI" /D "%~dp0" cmd /k call "%~dp0scripts\run_ui.bat"

echo.
echo API docs: http://127.0.0.1:8000/docs
echo Web UI:   http://127.0.0.1:8501
echo Close the two new terminal windows to stop the services.
endlocal
