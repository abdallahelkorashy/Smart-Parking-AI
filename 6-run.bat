@echo off
REM Smart Parking: double-click this file on Windows.
REM It needs nothing installed except Python 3.9 or newer.
setlocal
cd /d "%~dp0"

if /i "%~1"=="browser" goto browser

REM 1. find Python: the py launcher first, then python on the PATH
set "PY="
where py >nul 2>nul && set "PY=py"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY goto no_python

REM 2. a second copy of this file opens the browser once the server is listening
start "" /min "%~f0" browser

REM 3. run the server in this window; closing the window stops it
echo Starting Smart Parking with "%PY%"...
echo.
echo   Smart Parking  ->  http://localhost:8000
echo.
echo Close this window to stop the server.
echo.
"%PY%" server.py
if errorlevel 1 goto failed
goto end

:browser
REM give the server a moment, then open the page
timeout /t 3 /nobreak >nul 2>nul
if errorlevel 1 ping -n 4 127.0.0.1 >nul 2>nul
start "" http://localhost:8000
exit /b 0

:no_python
echo.
echo   Python was not found on this computer.
echo.
echo   1. Install Python 3.9 or newer from https://www.python.org/downloads/
echo   2. In the installer, tick "Add python.exe to PATH".
echo   3. Double-click run.bat again.
echo.
pause
exit /b 1

:failed
echo.
echo   The server stopped with an error (see the message above).
echo   If the message says the address is already in use, another copy is
echo   running: open http://localhost:8000 in your browser, or run
echo       python server.py 8001
echo   in this folder to use another port.
echo.
pause

:end
