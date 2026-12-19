# PowerShell Launcher for AI-Based Tamil Nadu Rural Government Scheme Recommender System
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "===========================================================================" -ForegroundColor Cyan
Write-Host "  AI-Based Tamil Nadu Rural Government Scheme Recommender System" -ForegroundColor White
Write-Host "  Starting Backend (Port 8000) and React Frontend (Port 5173)..." -ForegroundColor Cyan
Write-Host "===========================================================================" -ForegroundColor Cyan

Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$Root\backend'; .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
Start-Sleep -Seconds 3
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$Root\frontend'; npm run dev"

Write-Host "`nLaunched!" -ForegroundColor Green
Write-Host "  Citizen & Admin Web App : http://localhost:5173"
Write-Host "  OpenAPI / Swagger Docs  : http://127.0.0.1:8000/docs"
