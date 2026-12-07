@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo   Starting ruo-jie shang-xie system
echo   (deng-ji shen-he fu-wu xi-tong)
echo ========================================

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python not found in PATH.
    echo Please install Python 3.10+ and add it to PATH first.
    pause
    exit /b 1
)

echo Checking write permission of current directory...
echo. > .write_test
if errorlevel 1 (
    echo [ERROR] Current directory is not writable.
    echo Please extract the source to a writable folder first.
    pause
    exit /b 1
)
del .write_test >nul 2>nul

echo Installing backend dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install backend dependencies.
    echo See the error message above.
    pause
    exit /b 1
)

set PORT=8080
:try_port
set ISUSED=0
for /f "tokens=5" %%a in ('netstat -ano ^| findstr /r /c":%PORT% .*LISTENING" 2^>nul') do set ISUSED=1
if "%ISUSED%"=="1" (
    echo Port %PORT% is in use, trying next port...
    set /a PORT+=1
    goto try_port
)
echo Using port %PORT%

echo Starting backend service...
start "ruojie-backend" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port %PORT%"

for /l %%i in (1,1,60) do (
    powershell -NoProfile -Command "if ((Test-NetConnection -ComputerName localhost -Port %PORT% -WarningAction SilentlyContinue).TcpTestSucceeded) { exit 0 } else { exit 1 }"
    if not errorlevel 1 goto ready
    timeout /t 2 >nul
)
echo [ERROR] Service did not start within 120 seconds.
echo See the backend window for details.
pause
exit /b 1

:ready
echo Service is up, opening browser...
start "" "http://localhost:%PORT%"
echo If the browser does not open, visit http://localhost:%PORT% manually.
echo Close the backend window to stop the service.
timeout /t 3 >nul
exit /b 0
