"""直接测试 AI API"""
from app import create_app, db
from app.models.user import User
import json

app = create_app()

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    print(f"用户：{admin.username}, ID: {admin.id}")

with app.test_request_context():
    from flask_login import login_user
    login_user(admin)
    
    from app.ai.routes import ai_bp, ai_engine
    app.register_blueprint(ai_bp, url_prefix='/ai')
    
    # 测试 AI 引擎
    print("\n测试 AI 引擎...")
    result = ai_engine.process("你好", admin.id, "test")
    print(f"意图：{result['intent']}")
    print(f"回复：{result['answer'][:100]}")
