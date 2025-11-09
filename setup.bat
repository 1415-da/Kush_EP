@echo off
REM Setup script for Face Recognition Attendance System (Windows)

echo Setting up Face Recognition Attendance System...
echo.

REM Check Python version
python --version
if errorlevel 1 (
    echo Error: Python is not installed. Please install Python 3.7 or higher.
    pause
    exit /b 1
)

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo Warning: Some packages may have failed to install.
    echo If dlib installation failed, you may need to:
    echo   1. Install Visual C++ Build Tools
    echo   2. Download dlib wheel from: https://github.com/sachadee/Dlib
    echo   3. Or try: pip install dlib
    echo.
)

echo.
echo Setup complete!
echo Run the application with: python attendance_app.py
pause

