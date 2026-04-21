"""
测试 AI 聊天功能
"""
from app import create_app, db
from app.models.user import User
from app.ai.engine import AIEngine

app = create_app()

with app.app_context():
    user = User.query.filter_by(username='admin').first()
    print(f"测试用户：{user.username} (ID: {user.id})")
    
    engine = AIEngine(use_llm=False)
    
    # 测试消息
    test_msg = "今天在拼多多平台花 10.38 元买了黑糯玉米"
    print(f"\n输入：{test_msg}")
    print("-" * 50)
    
    result = engine.process(test_msg, user.id, "test")
    print(f"意图：{result['intent']}")
    print(f"回复：\n{result['answer']}")
    
    print("\n✅ 测试完成！")
