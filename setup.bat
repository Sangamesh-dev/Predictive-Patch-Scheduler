@echo off
echo ========================================
echo  Predictive Patch Scheduler Setup
echo  Next-Level Hackathon Edition
echo ========================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo ✅ Python detected

REM Create virtual environment (optional but recommended)
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
    echo ✅ Virtual environment created
)

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📦 Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)

echo ✅ Setup completed successfully!
echo.
echo 🚀 To start the application, run:
echo    python run.py
echo.
echo 🌐 Then open: http://localhost:8000
echo.
pause