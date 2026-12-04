@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ========================================
echo   正在启动 三知三晓经营分析与财务对账系统
echo ========================================

where python >nul 2>nul
if errorlevel 1 (
    echo [错误] 没有找到 Python，请先安装 Python 3.10 或更高版本，并把 python 加入 PATH。
    pause
    exit /b 1
)

echo 检查项目目录写入权限...
echo. > .write_test
if errorlevel 1 (
    echo [错误] 当前目录不可写，请把源码包解压到有写权限的目录后再运行。
    pause
    exit /b 1
)
del .write_test >nul 2>nul

echo 正在安装后端依赖...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [错误] 后端依赖安装失败，请查看上面的错误信息。
    pause
    exit /b 1
)

echo 正在启动服务...
start "软件后端" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8080"

set PORT=8080
for /l %%i in (1,1,60) do (
    powershell -NoProfile -Command "if ((Test-NetConnection -ComputerName localhost -Port %PORT% -WarningAction SilentlyContinue).TcpTestSucceeded) { exit 0 } else { exit 1 }"
    if not errorlevel 1 goto ready
    timeout /t 2 >nul
)
echo [错误] 服务在 120 秒内没有启动成功，请查看后端窗口的错误信息。
pause
exit /b 1

:ready
echo 启动完成，正在打开浏览器...
start "" "http://localhost:%PORT%"
echo 如果浏览器没有自动打开，请手动访问 http://localhost:%PORT%
timeout /t 3 >nul
exit /b 0
