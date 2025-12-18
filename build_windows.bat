@echo off
REM Build script for AI Assistant on Windows
REM Creates an executable installer

echo ===== AI Assistant Windows Build Script =====
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    exit /b 1
)

echo Step 1: Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

echo.
echo Step 2: Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Step 3: Installing dependencies...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo Error installing dependencies
    exit /b 1
)

echo.
echo Step 4: Installing PyInstaller...
pip install -q pyinstaller

echo.
echo Step 5: Initializing database...
python main.py --initialize-db
if errorlevel 1 (
    echo Warning: Database initialization had issues but continuing...
)

echo.
echo Step 6: Building executable...
pyinstaller ^
    --name "AIAssistant" ^
    --windowed ^
    --icon=assets\icon.ico ^
    --add-data "configs:configs" ^
    --add-data "src:src" ^
    --add-data "ui:ui" ^
    --add-data "assets:assets" ^
    --hidden-import=sklearn.neighbors._typedefs ^
    --hidden-import=sklearn.tree._utils ^
    --collect-all vosk ^
    --collect-all pyttsx3 ^
    --onefile ^
    main.py

if errorlevel 1 (
    echo Error building executable
    exit /b 1
)

echo.
echo Build completed successfully!
echo Executable location: dist\AIAssistant.exe
echo.
echo You can now run: dist\AIAssistant.exe
pause
