@echo off
setlocal enabledelayedexpansion

echo.
echo ================================
echo Bharat Climate Sentinel
echo Auto-Startup Script
echo ================================
echo.

REM Get the project directory
set PROJECT_DIR=%~dp0
cd /d %PROJECT_DIR%

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found at venv\Scripts\activate.bat
    echo Please create the venv first: python -m venv venv
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if required dependencies are installed
python -c "import fastapi; import streamlit" 2>nul
if errorlevel 1 (
    echo [WARNING] Installing missing dependencies...
    pip install -r requirements.txt
)

echo.
echo [*] Starting Bharat Climate Sentinel...
echo.

REM Create new terminals for FastAPI and Streamlit
REM FastAPI terminal
start "FastAPI - Bharat Climate Sentinel" cmd /k "title FastAPI Server - Bharat Climate Sentinel & d:\bharat-climate\venv\Scripts\python.exe -m uvicorn mcp_server.main:app --reload --host 0.0.0.0 --port 8000"

REM Wait for FastAPI to start
echo [*] Waiting for FastAPI server to start...
timeout /t 3 /nobreak

REM Streamlit terminal
start "Streamlit - Bharat Climate Sentinel" cmd /k "title Streamlit Dashboard - Bharat Climate Sentinel & d:\bharat-climate\venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.port 8501"

REM Wait for Streamlit to start
echo [*] Waiting for Streamlit to start...
timeout /t 3 /nobreak

REM Open browser tabs
echo [*] Opening browser tabs...
start http://localhost:8000/docs
timeout /t 2 /nobreak
start http://localhost:8501

echo.
echo ================================
echo Services Started:
echo ================================
echo [1] FastAPI Server: http://localhost:8000
echo [2] Swagger Docs:   http://localhost:8000/docs
echo [3] Dashboard:      http://localhost:8501
echo.
echo [*] Press Ctrl+C in terminal windows to stop services.
echo.
pause
