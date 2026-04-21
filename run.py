"""
个人财务管理系统 - 启动脚本
"""
from app import create_app, db
from app.models.user import User, UserProfile
from app.models.category import Category, SYSTEM_CATEGORIES

app = create_app()

with app.app_context():
    # 创建表
    db.create_all()
    
    # 创建系统分类
    for t, cats in SYSTEM_CATEGORIES.items():
        for c in cats:
            if not Category.query.filter_by(name=c['name'], type=t, user_id=None).first():
                db.session.add(Category(name=c['name'], type=t, icon=c['icon'], color=c['color'], is_system=True))
    
    # 创建测试用户
    if not User.query.filter_by(username='admin').first():
        u = User(username='admin', email='admin@example.com')
        u.set_password('123456')
        db.session.add(u)
        db.session.flush()
        db.session.add(UserProfile(user_id=u.id))
    
    db.session.commit()
    print("[OK] Ready! User: admin / 123456")

print("Starting at http://127.0.0.1:5000")
app.run(debug=False, threaded=True, port=5000)
