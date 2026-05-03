$ErrorActionPreference = "SilentlyContinue"

$Ports = @(8449, 8000, 8501)

Write-Host "============================================"
Write-Host " Anti-Fraud Pioneer Pro - Stop"
Write-Host "============================================"

foreach ($port in $Ports) {
    $connections = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    $processIds = $connections | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($processId in $processIds) {
        if ($processId) {
            Write-Host "Stopping process $processId on port $port"
            Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
        }
    }
}

Write-Host ""
Write-Host "Done."
