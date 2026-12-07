@echo off
title Robot Brain
cd /d "%~dp0"
set VENV=%USERPROFILE%\.venvs\robot-brain
rem Keep uv's Python out of AppData: apps installed from the Microsoft Store
rem (like the Claude desktop app) see a private copy of AppData, so a Python
rem installed from inside them is missing when this file is double-clicked.
set UV_PYTHON_INSTALL_DIR=%USERPROFILE%\.python

rem already running? just open the dashboard
curl -s -m 3 http://127.0.0.1:8080/api/config >nul 2>&1 && (
  echo The robot brain is already running. Opening the dashboard...
  start "" http://127.0.0.1:8080
  timeout /t 3 >nul
  exit /b
)

rem a venv whose base Python has gone missing is rebuilt
if exist "%VENV%\Scripts\python.exe" (
  "%VENV%\Scripts\python.exe" -c "import fastapi" >nul 2>&1 || (
    echo The Python environment is broken. Rebuilding it...
    rmdir /s /q "%VENV%"
  )
)
if not exist "%VENV%\Scripts\pythonw.exe" (
  echo First run: creating the Python environment...
  uv venv --python 3.12 "%VENV%" || goto :err
  uv pip install --python "%VENV%" -r requirements.txt || goto :err
)
if not exist "models\kokoro-v1.0.onnx" (
  echo Downloading the Kokoro voice model...
  if not exist models mkdir models
  curl -L -o models\kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
  curl -L -o models\voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
)

rem make sure Ollama is running
curl -s -m 2 http://127.0.0.1:11434/api/version >nul 2>&1 || (
  echo Starting Ollama...
  start "" "%LOCALAPPDATA%\Programs\Ollama\ollama app.exe"
  timeout /t 5 >nul
)

echo Starting the robot brain in the background...
if not exist logs mkdir logs
set OPEN_BROWSER=1
start "" "%VENV%\Scripts\pythonw.exe" brain.py --supervise

rem wait until it answers (up to 60 s)
for /l %%i in (1,1,60) do (
  curl -s -m 3 http://127.0.0.1:8080/api/config >nul 2>&1 && goto :ok
  timeout /t 1 >nul
)
echo.
echo The brain did not start. Last lines of logs\brain_console.log:
echo ------------------------------------------------------------
powershell -NoProfile -Command "Get-Content 'logs\brain_console.log' -Tail 25"
echo ------------------------------------------------------------
echo Send a screenshot of this window to Claude.
pause
exit /b

:ok
echo.
echo  Robot brain is running in the background.
echo  Dashboard: http://127.0.0.1:8080  (opens by itself)
echo  It keeps running after this window closes. To stop it, run stop_brain.bat
timeout /t 6 >nul
exit /b

:err
echo Setup failed. Is uv installed?  winget install astral-sh.uv
pause
