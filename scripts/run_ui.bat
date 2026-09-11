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
set STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
echo Starting Metro Agent UI on http://127.0.0.1:8501
"%METRO_PY%" -m streamlit run frontend\streamlit_app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
if errorlevel 1 (
    echo.
    echo UI stopped with an error. Check the message above.
    pause
)
