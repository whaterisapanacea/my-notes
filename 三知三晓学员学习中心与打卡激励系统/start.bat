@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ========================================
echo   正在启动 三知三晓学员学习中心与打卡激励系统
echo ========================================

where go >nul 2>nul
if errorlevel 1 (
    echo [错误] 没有找到 Go，请先安装 Go 1.20 或更高版本并加入 PATH。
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

if not exist "go.sum" (
    echo go.sum 不在包里，先拉依赖（需要联网）...
    go mod tidy
    if errorlevel 1 (
        echo [错误] 依赖下载失败，请检查网络或配置 GOPROXY 镜像后重试。
        pause
        exit /b 1
    )
)

echo 正在编译...
go build -ldflags="-s -w" -o app.exe .
if errorlevel 1 (
    echo [错误] 编译失败，请查看上面的错误信息。
    pause
    exit /b 1
)

echo 正在启动服务...
start "三知三晓后端" cmd /k "app.exe"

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
