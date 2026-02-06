# PowerShell script to start Frontend
# Run: powershell -ExecutionPolicy Bypass -File ".\START_FRONTEND.ps1"

Write-Host "🚀 Starting Frontend Server..." -ForegroundColor Cyan
Write-Host "Location: web/frontend" -ForegroundColor Gray

cd "D:\AIML\emotion_learning_system\web\frontend"

Write-Host ""
Write-Host "Prerequisites:" -ForegroundColor Yellow
Write-Host "1. Backend must be running on http://localhost:5000" -ForegroundColor Yellow
Write-Host ""

Write-Host "Starting npm start..." -ForegroundColor Green
npm start

Write-Host "✓ Frontend running on http://localhost:3000" -ForegroundColor Green
Write-Host "Open browser and navigate to: http://localhost:3000" -ForegroundColor Green
