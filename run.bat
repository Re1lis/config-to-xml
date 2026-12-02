@echo off
setlocal
if exist "%~dp0.venv\Scripts\python.exe" goto :venv
where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.10 or newer and add it to PATH.
    exit /b 9009
)
python "%~dp0src\main.py" %*
exit /b %errorlevel%

:venv
"%~dp0.venv\Scripts\python.exe" "%~dp0src\main.py" %*
exit /b %errorlevel%

