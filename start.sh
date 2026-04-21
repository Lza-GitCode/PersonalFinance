#!/bin/bash
# 个人财务管理系统 - Linux/Mac 启动脚本

echo "========================================"
echo "  个人财务管理系统"
echo "========================================"
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "[提示] 未找到虚拟环境，正在创建..."
    python3 -m venv venv
    echo "[提示] 虚拟环境创建完成"
    echo ""
fi

# 激活虚拟环境
echo "[信息] 激活虚拟环境..."
source venv/bin/activate

# 检查并安装依赖
if [ ! -f "venv/lib/python$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')/site-packages/flask/__init__.py" ]; then
    echo "[提示] 正在安装依赖..."
    pip install -r requirements.txt
    echo "[提示] 依赖安装完成"
    echo ""
fi

# 初始化数据库（如果不存在）
if [ ! -f "instance/finance.db" ]; then
    echo "[提示] 正在初始化数据库..."
    python init_db.py
    echo "[提示] 数据库初始化完成"
    echo ""
fi

# 启动应用
echo "========================================"
echo "  正在启动服务器..."
echo "  访问地址：http://localhost:5000"
echo "  测试用户：admin / 123456"
echo "========================================"
echo ""

python run.py
