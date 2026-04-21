"""
测试 AI 聊天和持久化功能
"""
from app import create_app, db
from app.models.user import User
from app.models.ai_models import AIConversation
from app.ai.engine import AIEngine

app = create_app()

with app.app_context():
    # 获取测试用户
    user = User.query.filter_by(username='admin').first()
    if not user:
        print("创建测试用户...")
        user = User(username='test_ai', email='test_ai@example.com')
        user.set_password('123456')
        db.session.add(user)
        db.session.flush()
    
    print(f"测试用户 ID: {user.id}")
    print()
    
    # 测试 AI 引擎
    engine = AIEngine(use_llm=False)  # 使用本地引擎
    
    # 测试用例
    test_messages = [
        "今天在拼多多花 15.38 元买面包",
        "收到工资 5000 元",
        "帮我分析这个月的消费"
    ]
    
    for msg in test_messages:
        print(f"输入：{msg}")
        print("-" * 50)
        
        result = engine.process(msg, user.id, "test_session")
        print(f"意图：{result['intent']}")
        print(f"回复：{result['answer'][:200]}")
        print()
    
    # 查询保存的对话
    conversations = AIConversation.query.filter_by(
        user_id=user.id,
        is_deleted=False
    ).all()
    
    print(f"已保存对话数：{len(conversations)}")
    for conv in conversations[-3:]:
        print(f"  - Q: {conv.question[:50]}")
        print(f"    A: {conv.answer[:50]}")
    
    db.session.commit()
    print("\n✅ 测试完成！")
