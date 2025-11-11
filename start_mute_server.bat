@echo off
:: ============================================
:: Teams/Zoom Mute Server Launcher
:: Port: 5003
:: ============================================

:: Navigate to script directory
cd /d "C:\msworks\tmuter"

:: Use py launcher instead of python
where py >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python launcher not found!
    echo Please install Python from python.org
    pause
    exit /b 1
)

:: Check if required packages are installed
py -c "import fastapi" 2>nul
if errorlevel 1 (
    echo Required packages not found. Installing...
    py -m pip install fastapi uvicorn pynput pygetwindow
    echo.
    echo Installation complete!
    echo.
)

:: Check pygetwindow separately (for Teams auto-focus)
py -c "import pygetwindow" 2>nul
if errorlevel 1 (
    echo Installing Teams auto-focus support...
    py -m pip install pygetwindow
    echo.
)

:: Start the mute server with specified port
py mute_server.py --port 5003

pause

:: ============================================
:: STARTUP INSTRUCTIONS:
:: 1. Press Win+R
:: 2. Type: shell:startup
:: 3. Copy a shortcut of start_hidden.vbs there
:: ============================================