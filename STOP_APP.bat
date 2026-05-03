@echo off
setlocal
title Anti-Fraud Pioneer Pro - STOP

cd /d "%~dp0"

powershell -NoProfile -ExecutionPolicy Bypass -Command "$ports=@(8449,8000,8501); foreach($port in $ports){ $conns=Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue; foreach($conn in $conns){ if($conn.OwningProcess){ Write-Host ('Stopping port ' + $port + ' process ' + $conn.OwningProcess); Stop-Process -Id $conn.OwningProcess -Force -ErrorAction SilentlyContinue } } }"

echo.
echo Stopped project services on ports 8449 / 8000 / 8501.
pause

endlocal
