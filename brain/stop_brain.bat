@echo off
title Stop Robot Brain
cd /d "%~dp0"
if not exist logs mkdir logs
echo stop> logs\stop.flag
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -match 'brain\.py.{0,2}--(supervise|log)' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo The robot brain is stopped.
timeout /t 3 >nul
