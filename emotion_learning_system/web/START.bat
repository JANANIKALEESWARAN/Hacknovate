@echo off
REM MERN Stack Quick Start Script for Windows
REM This script provides instructions for starting all services

echo.
echo ============================================================
echo   Emotion-Aware Adaptive Learning System - MERN Stack
echo ============================================================
echo.

echo Checking prerequisites...
node --version >nul 2>&1
if errorlevel 1 (
    echo Error: Node.js is not installed
    echo Download from https://nodejs.org
    pause
    exit /b 1
)

echo Node.js is installed: 
node --version
echo.

echo This script requires 4 terminals to run all services:
echo.
echo Terminal 1 - MongoDB:
echo   mongod
echo   (Keep running)
echo.
echo Terminal 2 - Backend:
echo   cd web\backend
echo   npm install (first time only)
echo   npm run dev
echo.
echo Terminal 3 - Frontend:
echo   cd web\frontend
echo   npm install (first time only)
echo   npm start
echo.
echo Terminal 4 - Python ML API:
echo   python -m uvicorn src.api:app --reload
echo.
echo ============================================================
echo.
echo After all services are running:
echo   Frontend:  http://localhost:3000
echo   Backend:   http://localhost:5000
echo   ML API:    http://localhost:8000
echo.
pause
