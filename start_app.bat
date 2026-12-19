@echo off
title AI-Based Tamil Nadu Rural Government Scheme Recommender Launcher
echo ===========================================================================
echo   AI-Based Tamil Nadu Rural Government Scheme Recommender System
echo   Independent Informational Engineering Prototype (All 38 TN Districts)
echo ===========================================================================
echo.

echo [1/2] Starting FastAPI Backend & Hybrid AI/ML Engine on http://127.0.0.1:8000 ...
start "TN Scheme Backend (FastAPI)" cmd /k "cd /d "%~dp0backend" && .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

timeout /t 3 /nobreak >nul

echo [2/2] Starting React + Tailwind Digital Governance Frontend on http://localhost:5173 ...
start "TN Scheme Frontend (React + Vite)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo Application launching!
echo   Frontend UI : http://localhost:5173
echo   Swagger API : http://127.0.0.1:8000/docs
echo.
pause
