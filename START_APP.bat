@echo off
setlocal
title Anti-Fraud Pioneer Pro - START

cd /d "%~dp0"

echo Starting Anti-Fraud Pioneer Pro...
echo Please keep this window open until it says success.
echo.

py -3.12 run_anti_fraud_pro.py

echo.
echo If startup succeeded, open:
echo http://localhost:8449
echo.
echo Press any key to close this launcher window. Services will keep running.
pause >nul

endlocal
