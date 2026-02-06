# PowerShell script to start Backend
# Run: powershell -ExecutionPolicy Bypass -File ".\START_BACKEND.ps1"

Write-Host "🚀 Starting Backend Server..." -ForegroundColor Cyan
Write-Host "Location: web/backend" -ForegroundColor Gray

cd "D:\AIML\emotion_learning_system\web\backend"

Write-Host ""
Write-Host "⚠️  Prerequisites:" -ForegroundColor Yellow
Write-Host "1. MongoDB must be running (local or Atlas configured)" -ForegroundColor Yellow
Write-Host "2. Update web/backend/.env with MongoDB connection string" -ForegroundColor Yellow
Write-Host "3. Python ML API running on http://localhost:8000 (optional but recommended)" -ForegroundColor Yellow
Write-Host ""

Write-Host "Starting npm dev..." -ForegroundColor Green
npm run dev

Write-Host "✓ Backend running on http://localhost:5000" -ForegroundColor Green
