@echo off
REM Stock Price Prediction System - Startup Script for Windows

echo.
echo ========================================
echo Stock Price Prediction System
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo Error: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

echo Python version:
python --version
echo.
echo Node.js version:
node --version
echo.

REM Install backend dependencies
echo Installing backend dependencies...
pip install -r requirements.txt >nul 2>&1
pip install flask flask-cors >nul 2>&1
if errorlevel 1 (
    echo Error: Failed to install backend dependencies
    pause
    exit /b 1
)
echo Backend dependencies installed successfully.
echo.

REM Install frontend dependencies
echo Installing frontend dependencies...
cd frontend
call npm install >nul 2>&1
if errorlevel 1 (
    echo Error: Failed to install frontend dependencies
    cd ..
    pause
    exit /b 1
)
echo Frontend dependencies installed successfully.
cd ..
echo.

REM Start backend server
echo Starting backend API server on http://localhost:5000...
start cmd /k "python src/api_server.py"
timeout /t 3 /nobreak

REM Start frontend server
echo Starting frontend development server on http://localhost:3000...
cd frontend
start cmd /k "npm run dev"
cd ..

echo.
echo ========================================
echo System started successfully!
echo ========================================
echo.
echo Frontend:  http://localhost:3000
echo Backend:   http://localhost:5000
echo.
echo Press Ctrl+C in each terminal to stop the servers.
echo.
pause
