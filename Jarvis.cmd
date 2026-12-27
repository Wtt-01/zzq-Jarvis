@echo off
rem Launch Jarvis (Edge app window) from a source checkout. No machine-specific paths inside.
setlocal
cd /d "%~dp0"
set "ENTRY=%~dp0app\launch_edge.py"
set "PYW="
set "PYARGS="

if exist "%~dp0.venv\Scripts\pythonw.exe" set "PYW=%~dp0.venv\Scripts\pythonw.exe"
if not defined PYW if exist "%~dp0venv\Scripts\pythonw.exe" set "PYW=%~dp0venv\Scripts\pythonw.exe"

if not defined PYW (
  where py >nul 2>nul
  if not errorlevel 1 (
    py -3.12 -c "import sys" >nul 2>nul
    if not errorlevel 1 (
      set "PYW=pyw"
      set "PYARGS=-3.12"
    ) else (
      set "PYW=pyw"
      set "PYARGS=-3"
    )
  )
)
if not defined PYW (
  where pythonw >nul 2>nul
  if not errorlevel 1 set "PYW=pythonw"
)
if not defined PYW (
  echo [Jarvis] Python 3 was not found. Install Python 3.12 and add it to PATH, then run:
  echo           python app\install.py
  echo           python app\launch_edge.py
  pause
  exit /b 1
)
if "%JARVIS_LAUNCH_DRY%"=="1" (
  echo "%PYW%" %PYARGS% "%ENTRY%"
  exit /b 0
)
start "" "%PYW%" %PYARGS% "%ENTRY%"
