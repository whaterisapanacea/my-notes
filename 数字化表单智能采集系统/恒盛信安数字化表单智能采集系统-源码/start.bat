@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PORT=8088

echo ==========================================
echo   数字化表单智能采集系统 V1.0
echo ==========================================

rem 启动前先清掉端口：上次没退干净的话这里会残留同一个程序
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":%PORT% " ^| findstr "LISTENING"') do (
    echo 端口 %PORT% 被进程 %%p 占用，先结束它
    taskkill /f /pid %%p >nul 2>&1
)

set EXE_DIR=%~dp0软件系统\数字化表单智能采集系统
if exist "%EXE_DIR%\数字化表单智能采集系统.exe" (
    echo 正在启动程序...
    start "" "%EXE_DIR%\数字化表单智能采集系统.exe"
) else (
    echo 未找到打包好的程序，改用开发方式启动（需要 JDK 17）
    if exist "form-platform\form-api\target\form-platform.jar" (
        start "form-platform" java -jar "form-platform\form-api\target\form-platform.jar"
    ) else (
        echo 请先执行: cd form-platform ^&^& mvn package -DskipTests
        pause
        exit /b 1
    )
)

rem 等端口起来再开浏览器，最多等 60 秒
set /a COUNT=0
:WAIT
timeout /t 2 /nobreak >nul
set /a COUNT+=1
netstat -ano | findstr ":%PORT% " | findstr "LISTENING" >nul
if errorlevel 1 (
    if %COUNT% GEQ 30 (
        echo 启动超时，请检查程序窗口是否有报错
        pause
        exit /b 1
    )
    goto WAIT
)

echo 启动完成，浏览器打开 http://127.0.0.1:%PORT%/
start "" http://127.0.0.1:%PORT%/
