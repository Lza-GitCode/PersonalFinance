"""
个人财务管理系统 - 优化启动脚本
使用 Waitress WSGI 服务器，性能更好
"""
import os
from app import create_app, db
from app.models.user import User, UserProfile
from app.models.category import Category, SYSTEM_CATEGORIES


def init_system_categories():
    """初始化系统分类"""
    with app.app_context():
        for type_name, categories in SYSTEM_CATEGORIES.items():
            for cat_data in categories:
                existing = Category.query.filter_by(
                    name=cat_data['name'],
                    type=type_name,
                    user_id=None
                ).first()
                
                if not existing:
                    category = Category(
                        name=cat_data['name'],
                        type=type_name,
                        icon=cat_data['icon'],
                        color=cat_data['color'],
                        is_system=True
                    )
                    db.session.add(category)
        
        db.session.commit()


def create_test_user():
    """创建测试用户"""
    with app.app_context():
        existing = User.query.filter_by(username='admin').first()
        if not existing:
            user = User(
                username='admin',
                email='admin@example.com',
                phone='13812345678'
            )
            user.set_password('123456')
            db.session.add(user)
            db.session.flush()
            
            profile = UserProfile(user_id=user.id)
            db.session.add(profile)
            db.session.commit()
            
            print("✅ 测试用户已创建：admin / 123456")


if __name__ == '__main__':
    print("=" * 60)
    print("  个人财务管理系统 - 优化版")
    print("  使用 Waitress WSGI 服务器")
    print("=" * 60)
    
    # 初始化系统分类
    print("\n📋 初始化系统分类...")
    init_system_categories()
    print("✅ 系统分类初始化完成")
    
    # 创建测试用户
    print("\n👤 创建测试用户...")
    create_test_user()
    
    # 创建应用
    print("\n🚀 启动服务器...")
    app = create_app('development')
    
    print("\n" + "=" * 60)
    print("  访问地址：http://localhost:5000")
    print("  测试账户：admin / 123456")
    print("=" * 60)
    print("\n按 Ctrl+C 停止服务器\n")
    
    # 使用 Waitress 启动
    try:
        from waitress import serve
        serve(
            app,
            host='0.0.0.0',
            port=5000,
            threads=8,          # 8 个线程处理请求
            connection_limit=25, # 最大连接数
            cleanup_interval=30, # 30 秒清理一次
            channel_timeout=60,  # 60 秒超时
            recvbuf=8192,        # 接收缓冲区
            sendbuf=8192,        # 发送缓冲区
        )
    except ImportError:
        print("❌ Waitress 未安装，正在安装...")
        import subprocess
        subprocess.check_call(['pip', 'install', 'waitress', '-i', 'https://pypi.tuna.tsinghua.edu.cn/simple'])
        print("✅ Waitress 安装完成，请重新运行此脚本")
