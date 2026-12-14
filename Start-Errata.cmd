@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 goto :failed
)
".venv\Scripts\python.exe" -c "import fastapi,uvicorn,pydantic;assert (fastapi.__version__,uvicorn.__version__,pydantic.__version__)==('0.141.1','0.52.1','2.13.4')" >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto :failed
)
if not defined ERRATA_PORT set ERRATA_PORT=8000
echo.
echo Open the local address printed below after startup. Use fictional information only.
echo Keep this window open. Press Ctrl+C to stop.
".venv\Scripts\python.exe" -m backend
if errorlevel 1 goto :failed
exit /b 0
:failed
echo.
echo Check Python 3.12, the py launcher and your internet connection for the first install.
echo See README.md for manual setup or open demo\Errata-Health.html for the offline walkthrough.
pause
exit /b 1

