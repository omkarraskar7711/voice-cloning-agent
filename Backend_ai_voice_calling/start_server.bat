@echo off
title AI Voice Calling Agent - Backend Server
echo.
echo  =============================================
echo   AI Voice Calling Agent - Backend Server
echo  =============================================
echo.
echo  Dashboard : http://127.0.0.1:8000
echo  API Docs  : http://127.0.0.1:8000/docs
echo  Health    : http://127.0.0.1:8000/health
echo.
echo  Press Ctrl+C to stop the server.
echo.

cd /d "%~dp0backend"
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000

pause
