@echo off
rem Run GST Billing from source on Windows
cd /d "%~dp0"

echo Installing dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo Starting GST Billing...
python main.py
if errorlevel 1 goto :error
goto :eof

:error
echo.
echo Something went wrong. Make sure Python 3.12+ is installed
echo and that "python" is available in PATH.
pause
