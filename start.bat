@echo off
setlocal enabledelayedexpansion
title TrafficSense AI - Local Development Launcher

echo ==============================================================================
echo   TrafficSense AI - Intelligent Traffic Pattern Analysis & Forecasting System
echo ==============================================================================
echo.

:: 1. Check Python installation
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ and re-run this script.
    pause
    exit /b 1
)

:: 2. Check Node / npm installation
where npm >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Node.js / npm is not installed or not in PATH.
    echo Please install Node.js 18+ and re-run this script.
    pause
    exit /b 1
)

:: 3. Verify Python dependencies
echo [*] Checking Python dependencies...
python -c "import fastapi, uvicorn, pandas, numpy, sklearn, sqlalchemy" >nul 2>nul
if %errorlevel% neq 0 (
    echo [!] Installing required backend dependencies...
    pip install -r backend\requirements.txt
)

:: 4. Verify Node dependencies
if not exist "frontend\node_modules\" (
    echo [!] Installing frontend dependencies...
    call npm --prefix frontend install
)

:: 5. Initialize Database schemas and seed data
echo [*] Verifying and synchronizing local database...
python -c "import sys; sys.path.insert(0, 'backend'); from app.db.init_db import init_db; init_db()" >nul 2>nul

:: 6. Check for duplicate processes on port 8000 / 5173
echo [*] Checking for existing instances on port 8000 and 5173...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000" ^| findstr "LISTENING"') do (
    echo [!] Found existing process on port 8000 (PID: %%a). Terminating...
    taskkill /f /pid %%a >nul 2>nul
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":5173" ^| findstr "LISTENING"') do (
    echo [!] Found existing process on port 5173 (PID: %%a). Terminating...
    taskkill /f /pid %%a >nul 2>nul
)

:: 7. Start FastAPI Backend in background window
echo [*] Starting FastAPI Backend on http://127.0.0.1:8000 ...
start "TrafficSense AI - FastAPI Backend" cmd /k "python backend\run.py"

:: 8. Start React + Vite Frontend in background window
echo [*] Starting Vite Frontend on http://127.0.0.1:5173 ...
start "TrafficSense AI - React Frontend" cmd /k "npm --prefix frontend run dev"

echo.
echo ==============================================================================
echo   TrafficSense AI Local Services Running Successfully!
echo ==============================================================================
echo.
echo   * Web Dashboard UI:     http://localhost:5173
echo   * FastAPI Backend API:   http://localhost:8000
echo   * Interactive Swagger:   http://localhost:8000/docs
echo   * System Health Probe:   http://localhost:8000/api/health
echo.
echo   To stop all services:
echo   - Close the two opened terminal windows, or run: stop.bat
echo ==============================================================================
echo.
pause
