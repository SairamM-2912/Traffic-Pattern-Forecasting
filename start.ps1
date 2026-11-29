# TrafficSense AI - PowerShell Local Services Launcher
$Host.UI.RawUI.WindowTitle = "TrafficSense AI - Local Development Launcher"

Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host "  TrafficSense AI - Intelligent Traffic Pattern Analysis & Forecasting System" -ForegroundColor White
Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Check Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Error "Python is not installed or not in PATH. Please install Python 3.10+."
    exit 1
}

# 2. Check npm
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Error "Node.js / npm is not installed or not in PATH. Please install Node.js 18+."
    exit 1
}

# 3. Check and terminate duplicate listeners on ports 8000 and 5173
Write-Host "[*] Checking for duplicate listeners on ports 8000 and 5173..." -ForegroundColor Gray
$p8000 = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($p8000) {
    Write-Host "[!] Terminating stale process on port 8000 (PID: $($p8000.OwningProcess))..." -ForegroundColor Yellow
    Stop-Process -Id $p8000.OwningProcess -Force -ErrorAction SilentlyContinue
}
$p5173 = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue
if ($p5173) {
    Write-Host "[!] Terminating stale process on port 5173 (PID: $($p5173.OwningProcess))..." -ForegroundColor Yellow
    Stop-Process -Id $p5173.OwningProcess -Force -ErrorAction SilentlyContinue
}

# 4. Synchronize database
Write-Host "[*] Verifying and synchronizing relational database..." -ForegroundColor Gray
python -c "import sys; sys.path.insert(0, 'backend'); from app.db.init_db import init_db; init_db()"

# 5. Launch Backend
Write-Host "[*] Launching FastAPI Backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
Start-Process powershell -WorkingDirectory $PSScriptRoot -ArgumentList "-NoExit", "-Command", "python backend/run.py"

# 6. Launch Frontend
Write-Host "[*] Launching Vite Frontend on http://127.0.0.1:5173 ..." -ForegroundColor Cyan
Start-Process powershell -WorkingDirectory (Join-Path $PSScriptRoot "frontend") -ArgumentList "-NoExit", "-Command", "npm.cmd run dev"

Start-Sleep -Seconds 2

Write-Host ""
Write-Host "==============================================================================" -ForegroundColor Green
Write-Host "  TrafficSense AI Services Running Successfully!" -ForegroundColor White
Write-Host "==============================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "  * Web Dashboard UI:     http://localhost:5173" -ForegroundColor White
Write-Host "  * FastAPI Backend API:   http://localhost:8000" -ForegroundColor White
Write-Host "  * Interactive Swagger:   http://localhost:8000/docs" -ForegroundColor White
Write-Host "  * System Health Probe:   http://localhost:8000/api/health" -ForegroundColor White
Write-Host ""
Write-Host "  To stop services, run: .\stop.ps1 or close the opened terminal windows." -ForegroundColor Gray
Write-Host "==============================================================================" -ForegroundColor Green
