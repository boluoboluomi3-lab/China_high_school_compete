$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$AppPort = 8449
$ApiPort = 8000
$OldAppPort = 8501

function Stop-Port {
    param([int]$Port)

    $connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    $processIds = $connections | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($processId in $processIds) {
        if ($processId) {
            Write-Host "Stopping process $processId on port $Port"
            Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
        }
    }
}

Write-Host "============================================"
Write-Host " Anti-Fraud Pioneer Pro - Start"
Write-Host "============================================"
Write-Host "Project dir: $ProjectDir"
Write-Host "App URL: http://localhost:$AppPort"
Write-Host "API URL: http://127.0.0.1:$ApiPort"
Write-Host ""

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python launcher 'py' was not found. Please install Python or add it to PATH."
}

Write-Host "[1/4] Cleaning old ports..."
Stop-Port $AppPort
Stop-Port $ApiPort
Stop-Port $OldAppPort

Set-Location -LiteralPath $ProjectDir

Write-Host "[2/4] Checking local database..."
py -3.12 -c "from backend.local_store import get_store; print(get_store().db_path)"
if ($LASTEXITCODE -ne 0) {
    throw "Database initialization failed. Please check py -3.12 and dependencies."
}

Write-Host "[3/4] Starting local API..."
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-NoProfile",
    "-ExecutionPolicy", "Bypass",
    "-Command",
    "Set-Location -LiteralPath '$ProjectDir'; py -3.12 -m uvicorn backend.api_server:app --host 127.0.0.1 --port $ApiPort"
) -WindowStyle Normal

Write-Host "[4/4] Starting Streamlit app..."
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-NoProfile",
    "-ExecutionPolicy", "Bypass",
    "-Command",
    "Set-Location -LiteralPath '$ProjectDir'; py -3.12 -m streamlit run python\improved_app.py --server.port=$AppPort --browser.gatherUsageStats=false"
) -WindowStyle Normal

Start-Sleep -Seconds 5
Start-Process "http://localhost:$AppPort"

Write-Host ""
Write-Host "Started. Open: http://localhost:$AppPort"
