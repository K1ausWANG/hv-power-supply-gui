@echo off
:: HV Power Supply Controller Launcher
:: Author: Chen WANG
:: ========================================

echo.
echo ========================================
echo  HV Power Supply Controller
echo ========================================
echo.
echo Starting application...
echo.

:: Change to script directory
cd /d "%~dp0"

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.8 or higher from https://www.python.org/
    echo.
    pause
    exit /b 1
)

:: Check if required packages are installed
echo Checking dependencies...
python -c "import nicegui" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] nicegui not found. Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies!
        pause
        exit /b 1
    )
)

python -c "import serial" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] pyserial not found. Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies!
        pause
        exit /b 1
    )
)

echo.
echo Dependencies OK!
echo.
echo Starting HV Power Controller...
echo The web interface will open at: http://localhost:80
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

:: Run the application
python hv_power_controller.py

:: If the script exits, pause to show any error messages
if errorlevel 1 (
    echo.
    echo [ERROR] Application exited with error!
    pause
)
