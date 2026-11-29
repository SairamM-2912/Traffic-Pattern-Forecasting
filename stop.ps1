# TrafficSense AI - Stop Running Local Services
Write-Host "Stopping TrafficSense AI services on ports 8000 and 5173..." -ForegroundColor Yellow

$p8000 = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($p8000) {
    Stop-Process -Id $p8000.OwningProcess -Force -ErrorAction SilentlyContinue
    Write-Host "Stopped backend service on port 8000 (PID: $($p8000.OwningProcess))." -ForegroundColor Gray
}

$p5173 = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue
if ($p5173) {
    Stop-Process -Id $p5173.OwningProcess -Force -ErrorAction SilentlyContinue
    Write-Host "Stopped frontend service on port 5173 (PID: $($p5173.OwningProcess))." -ForegroundColor Gray
}

Write-Host "All TrafficSense AI services stopped successfully." -ForegroundColor Green
