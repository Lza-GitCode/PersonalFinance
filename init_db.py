"""
数据库初始化脚本
用于创建初始数据和系统分类
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User, UserProfile
from app.models.category import Category, SYSTEM_CATEGORIES


def init_db():
    """初始化数据库"""
    app = create_app()
    
    with app.app_context():
        # 创建所有表
        db.create_all()
        print("数据库表已创建")
        
        # 初始化系统分类
        init_system_categories()
        
        # 创建测试用户（可选）
        create_test_user()
        
        print("数据库初始化完成!")


def init_system_categories():
    """初始化系统分类"""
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
                print(f"添加系统分类：{cat_data['name']} ({type_name})")
    
    db.session.commit()
    print("系统分类初始化完成")


def create_test_user():
    """创建测试用户"""
    # 检查是否已存在测试用户
    existing = User.query.filter_by(username='admin').first()
    if not existing:
        user = User(
            username='admin',
            email='admin@example.com'
        )
        user.set_password('123456')
        db.session.add(user)
        db.session.flush()
        
        # 创建用户资料
        profile = UserProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()
        
        print("测试用户已创建：admin / 123456")
    else:
        print("测试用户已存在")


if __name__ == '__main__':
    init_db()
