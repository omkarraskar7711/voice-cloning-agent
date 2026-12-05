#!/bin/bash

echo "============================================================"
echo "  AI VOICE CALLING AGENT - COMPLETE SYSTEM STARTUP"
echo "============================================================"
echo ""
echo "  Team Project by:"
echo "  - Omkar (AI Engine)"
echo "  - Sameer (Voice Engine)"
echo "  - Prathamesh (Backend)"
echo "  - Sandesh (Frontend)"
echo ""
echo "============================================================"
echo ""

echo "[1/3] Checking Python environment..."
python3 --version || { echo "ERROR: Python not found!"; exit 1; }

echo ""
echo "[2/3] Starting Unified Backend Server..."
echo ""
echo "  Backend API:  http://localhost:8000"
echo "  API Docs:     http://localhost:8000/docs"
echo "  AI Engine:    http://localhost:8000/api/ai"
echo "  Voice Engine: http://localhost:8000/api/voice"
echo ""
echo "  Press Ctrl+C to stop"
echo ""
echo "============================================================"
echo ""

# Use root venv
.venv/bin/python main.py
