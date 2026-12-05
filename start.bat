@echo off
title AI Voice Calling Agent - Complete System
color 0A

echo.
echo ============================================================
echo   AI VOICE CALLING AGENT - COMPLETE SYSTEM STARTUP
echo ============================================================
echo.
echo   Team Project by:
echo   - Omkar (AI Engine)
echo   - Sameer (Voice Engine)
echo   - Prathamesh (Backend)
echo   - Sandesh (Frontend)
echo.
echo ============================================================
echo.

echo [1/3] Checking Python environment...
python --version
if errorlevel 1 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

echo.
echo [2/3] Starting Unified Backend Server...
echo.
echo   Backend API:  http://localhost:8000
echo   API Docs:     http://localhost:8000/docs
echo   AI Engine:    http://localhost:8000/api/ai
echo   Voice Engine: http://localhost:8000/api/voice
echo.
echo   Press Ctrl+C to stop
echo.
echo ============================================================
echo.

REM Use root venv
.venv\Scripts\python.exe main.py

pause
