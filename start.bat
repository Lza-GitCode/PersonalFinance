@echo off
chcp 65001 >nul
echo ========================================
echo   个人财务管理系统
echo ========================================
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\python.exe" (
    echo [错误] 未找到虚拟环境！
    echo 请先运行：python -m venv venv
    pause
    exit /b 1
)

REM 激活虚拟环境
call venv\Scripts\activate

REM 清理旧进程
echo [信息] 清理旧进程...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":5000" ^| find "LISTENING"') do (
    taskkill /F /PID %%a /T 2>nul
)
timeout /t 2 /nobreak >nul
echo [完成] 清理完成
echo.

REM 启动应用
echo ========================================
echo   正在启动服务器...
echo   访问地址：http://localhost:5000
echo   测试账户：admin / 123456
echo ========================================
echo.
echo 按 Ctrl+C 停止服务器
echo.

python run.py

pause
