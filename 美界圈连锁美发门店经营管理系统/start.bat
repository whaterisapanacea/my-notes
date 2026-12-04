@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

rem 优先用程序目录里的免安装版本，双击就能跑
if exist "美界圈连锁美发门店经营管理系统.exe" (
    echo 正在启动美界圈连锁美发门店经营管理系统...
    start "" "美界圈连锁美发门店经营管理系统.exe"
    goto :eof
)
if exist "美界圈连锁美发门店经营管理系统-程序\美界圈连锁美发门店经营管理系统.exe" (
    echo 正在启动美界圈连锁美发门店经营管理系统...
    start "" "美界圈连锁美发门店经营管理系统-程序\美界圈连锁美发门店经营管理系统.exe"
    goto :eof
)

rem 没有免安装版本时，用本机 JDK 跑打好的 jar
where java >nul 2>nul
if errorlevel 1 (
    echo 没有找到 java 命令。
    echo 请先安装 JDK 17 并把 java 加进 PATH，或直接使用免安装程序目录。
    pause
    goto :eof
)

if not exist "target\meijiequan-1.0.jar" (
    echo 还没打包，正在编译...
    call mvn -q -DskipTests package
    if errorlevel 1 (
        echo 编译失败，请确认已安装 Maven 3.9 以上版本。
        pause
        goto :eof
    )
)

echo 服务启动后浏览器会打开 http://localhost:8080
java -jar "target\meijiequan-1.0.jar"
pause
