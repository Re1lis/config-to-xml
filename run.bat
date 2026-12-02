@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.10 or newer and add it to PATH.
    exit /b 9009
)
python src\main.py %*
exit /b %errorlevel%

