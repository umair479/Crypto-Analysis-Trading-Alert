@echo off
REM Start Crypto Trading Bot Web Interface
REM This script will start the Flask web application

echo.
echo ======================================
echo   Crypto Trading Analysis Bot
echo ======================================
echo.

REM Check if .env file exists
if not exist .env (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env and configure your credentials.
    echo.
    echo Run this command:
    echo   copy .env.example .env
    echo.
    pause
    exit /b 1
)

REM Check if venv exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

REM Install/update dependencies
echo.
echo Installing dependencies...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

REM Start the application
echo.
echo ✅ Starting Crypto Trading Bot...
echo.
echo 📊 Web Dashboard: http://127.0.0.1:5000
echo 📈 Signals: http://127.0.0.1:5000/signals
echo 📉 Analytics: http://127.0.0.1:5000/analytics
echo.
echo Press Ctrl+C to stop the bot
echo.

python app.py

pause
