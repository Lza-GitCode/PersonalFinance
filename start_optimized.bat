@echo off
REM 优化的启动脚本 - 使用 Waitress WSGI 服务器

echo ========================================
echo   个人财务管理系统 - 优化版
echo ========================================
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\python.exe" (
    echo [提示] 未找到虚拟环境，正在创建...
    python -m venv venv
    echo [提示] 虚拟环境创建完成
    echo.
)

REM 激活虚拟环境
call venv\Scripts\activate

REM 安装 waitress（如果未安装）
pip show waitress >nul 2>nul
if errorlevel 1 (
    echo [提示] 正在安装 Waitress WSGI 服务器...
    pip install waitress -i https://pypi.tuna.tsinghua.edu.cn/simple --quiet
    echo [提示] Waitress 安装完成
    echo.
)

REM 清理旧进程
echo [信息] 清理旧进程...
taskkill /F /FI "WINDOWTITLE eq 个人财务管理*" /T 2>nul
timeout /t 2 /nobreak >nul

REM 初始化数据库（如果需要）
if not exist "instance\finance.db" (
    echo [提示] 正在初始化数据库...
    python init_db.py
    echo [提示] 数据库初始化完成
    echo.
)

REM 启动应用
echo ========================================
echo   正在启动优化服务器...
echo   访问地址：http://localhost:5000
echo   测试账户：admin / 123456
echo ========================================
echo.
echo 按 Ctrl+C 停止服务器
echo.

REM 使用 waitress 启动（性能更好）
python -c "from waitress import serve; from app import create_app; app = create_app('development'); print('✅ Waitress 服务器已启动'); serve(app, host='0.0.0.0', port=5000, threads=8, connection_limit=25)"

pause
