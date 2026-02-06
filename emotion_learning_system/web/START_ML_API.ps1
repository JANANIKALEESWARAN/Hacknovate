# PowerShell script to start Python ML API
# Run: powershell -ExecutionPolicy Bypass -File ".\START_ML_API.ps1"

Write-Host "🚀 Starting Python ML API..." -ForegroundColor Cyan
Write-Host "Location: emotion_learning_system (parent)" -ForegroundColor Gray

cd "D:\AIML\emotion_learning_system"

Write-Host ""
Write-Host "Starting Uvicorn server..." -ForegroundColor Green
Write-Host "API will be available at: http://localhost:8000" -ForegroundColor Green
Write-Host ""

python -m uvicorn src.api:app --reload

Write-Host "✓ ML API running on http://localhost:8000" -ForegroundColor Green
