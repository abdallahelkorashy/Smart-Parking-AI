@echo off
REM Smart Parking: double-click this file on Windows.
REM It needs nothing installed except Python 3.9 or newer.
setlocal
cd /d "%~dp0"

REM A second copy of this file waits, then opens the page once the server is up.
if /i "%~1"=="browser" (
  ping -n 4 127.0.0.1 >nul 2>nul
  start "" http://localhost:8000
  exit /b 0
)

REM Find Python: the py launcher first, then python on the PATH.
set "PY="
where py >nul 2>nul && set "PY=py"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo.
  echo   Python was not found on this computer.
  echo.
  echo   1. Install Python 3.9 or newer from https://www.python.org/downloads/
  echo   2. In the installer, tick "Add python.exe to PATH".
  echo   3. Double-click run.bat again.
  echo.
  pause
  exit /b 1
)

start "" /min "%~f0" browser

echo Starting Smart Parking with "%PY%"...
echo.
echo   Smart Parking  -^>  http://localhost:8000
echo.
echo Close this window to stop the server.
echo.
"%PY%" server.py

echo.
echo   The server stopped. If the message above says the address is already
echo   in use, open http://localhost:8000 in your browser, or run
echo       python server.py 8001
echo   in this folder to use another port.
echo.
pause
