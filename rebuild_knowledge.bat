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
"%METRO_PY%" scripts\ingest_knowledge.py
if errorlevel 1 exit /b 1
echo Knowledge index rebuilt successfully.
endlocal
