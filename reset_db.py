"""
数据库重置脚本
用于删除并重新创建数据库，初始化系统数据
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User, UserProfile
from app.models.category import Category, SYSTEM_CATEGORIES


def reset_database():
    """重置数据库"""
    app = create_app()
    
    with app.app_context():
        # 删除所有表
        print("正在删除现有表...")
        db.drop_all()
        
        # 重新创建所有表
        print("正在创建新表...")
        db.create_all()
        print("数据库表创建完成")
        
        # 初始化系统分类
        print("\n正在初始化系统分类...")
        init_system_categories()
        
        # 创建测试用户
        print("\n正在创建测试用户...")
        create_test_user()
        
        print("\n✅ 数据库重置完成!")
        print("\n测试账户:")
        print("  用户名：admin")
        print("  密码：123456")
        print("  手机号：13812345678")


def init_system_categories():
    """初始化系统分类"""
    for type_name, categories in SYSTEM_CATEGORIES.items():
        for cat_data in categories:
            category = Category(
                name=cat_data['name'],
                type=type_name,
                icon=cat_data['icon'],
                color=cat_data['color'],
                is_system=True,
                user_id=None
            )
            db.session.add(category)
    
    db.session.commit()
    print(f"  已添加 {len(SYSTEM_CATEGORIES['income'])} 个收入分类")
    print(f"  已添加 {len(SYSTEM_CATEGORIES['expense'])} 个支出分类")


def create_test_user():
    """创建测试用户"""
    # 检查是否已存在
    existing = User.query.filter_by(username='admin').first()
    if existing:
        print("  测试用户已存在，跳过创建")
        return
    
    user = User(
        username='admin',
        email='admin@example.com',
        phone='13812345678'
    )
    user.set_password('123456')
    db.session.add(user)
    db.session.flush()
    
    # 创建用户资料
    profile = UserProfile(user_id=user.id)
    db.session.add(profile)
    db.session.commit()
    
    print("  测试用户 admin 创建成功")


if __name__ == '__main__':
    print("=" * 50)
    print("  数据库重置工具")
    print("=" * 50)
    print("\n⚠️ 警告：此操作将删除所有现有数据！\n")
    
    confirm = input("确定要继续吗？(yes/no): ")
    if confirm.lower() not in ['yes', 'y']:
        print("已取消操作")
        sys.exit(0)
    
    try:
        reset_database()
    except Exception as e:
        print(f"\n❌ 错误：{e}")
        sys.exit(1)
