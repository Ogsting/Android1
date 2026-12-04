@echo off
title EMP 后端服务（SpringMVC）
setlocal
cd /d "%~dp0"

set "SECRETS=%USERPROFILE%\.dsh\secrets\mysql.env"

if not "%MYSQL_PASSWORD%"=="" goto run

if exist "%SECRETS%" (
    for /f "usebackq tokens=1,* delims==" %%A in ("%SECRETS%") do (
        if /i "%%A"=="MYSQL_PASSWORD" set "MYSQL_PASSWORD=%%B"
    )
)

if "%MYSQL_PASSWORD%"=="" (
    echo 没有找到 MySQL 口令。
    set /p "MYSQL_PASSWORD=请输入 MySQL root 口令: "
    if not exist "%USERPROFILE%\.dsh\secrets" mkdir "%USERPROFILE%\.dsh\secrets"
    >"%SECRETS%" echo MYSQL_PASSWORD=%MYSQL_PASSWORD%
    echo 口令已保存到 %SECRETS%（不会进入代码仓库）
)

:run
echo.
echo ============================================
echo   EMP 后端启动中，端口 8080
echo   自测地址: http://localhost:8080/api/ping
echo   关闭本窗口即停止服务
echo ============================================
echo.

java -version >nul 2>nul
if errorlevel 1 (
    echo [错误] 未找到 java，请安装 JDK 21 或把 D:\java\jdk.21\bin 加入 PATH
    pause
    exit /b 1
)

if not exist "target\emp-server-1.0.0.jar" (
    echo [错误] 找不到 target\emp-server-1.0.0.jar，请先执行 mvn -DskipTests package
    pause
    exit /b 1
)

java -jar "target\emp-server-1.0.0.jar"

echo.
echo 服务已退出。
pause
