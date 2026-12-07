@echo off
title Robot Brain
cd /d "%~dp0"
set VENV=%USERPROFILE%\.venvs\robot-brain

rem already running? just open the dashboard
curl -s -m 2 http://127.0.0.1:8080/api/status >nul 2>&1 && (
  echo The robot brain is already running. Opening the dashboard...
  start "" http://127.0.0.1:8080
  timeout /t 3 >nul
  exit /b
)

if not exist "%VENV%\Scripts\python.exe" (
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

echo Starting the robot brain... the dashboard opens by itself when it is ready.
set OPEN_BROWSER=1
"%VENV%\Scripts\python.exe" brain.py
echo.
echo The robot brain stopped. If you see an error above, send a screenshot of this window.
pause
exit /b

:err
echo Setup failed. Is uv installed?  winget install astral-sh.uv
pause
