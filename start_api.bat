@echo off
REM Force use of specific Python version
set PATH=C:\Python312;C:\Python312\Scripts;%PATH%
cd /d "%~dp0"
call venv\Scripts\activate.bat
python main.py --mode api --no-reload
pause
