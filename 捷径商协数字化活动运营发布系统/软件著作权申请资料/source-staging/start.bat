@echo off
chcp 65001 >nul
cd /d %~dp0

rem 端口被占用就顺延到下一个可用端口，不杀进程
set PORT=8080
:checkport
netstat -ano | findstr /r /c:":%PORT% .*LISTENING" >nul 2>&1
if %errorlevel%==0 (
  set /a PORT+=1
  if %PORT%==8090 goto :fail
  goto checkport
)

rem 优先用打包好的 exe，没有则用 python 源码跑
if exist "dist\捷径商协数字化活动运营发布系统.exe" (
  start "" "dist\捷径商协数字化活动运营发布系统.exe"
) else (
  where python >nul 2>&1
  if %errorlevel%==0 (
    start "" python -m uvicorn app.main:app --port %PORT%
  ) else (
    goto :fail
  )
)

echo 服务已启动，端口 %PORT%
timeout /t 3 >nul
start http://localhost:%PORT%/static/index.html
exit /b 0

:fail
echo 端口 8080-8089 均被占用，且未找到可用的启动方式。
pause
