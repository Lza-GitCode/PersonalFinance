"""直接测试 AI 引擎"""
from app import create_app, db
from app.models.user import User

app = create_app()

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    print(f"用户：{admin.username}, ID: {admin.id}")
    
    # 测试 AI 引擎
    from app.ai.engine import AIEngine
    engine = AIEngine(use_llm=True)
    
    print("\n测试 1: 简单问候...")
    result = engine.process("你好", admin.id, "test")
    print(f"意图：{result['intent']}")
    print(f"回复：{result['answer']}")
    
    print("\n测试 2: 查询支出...")
    result = engine.process("我这个月花了多少钱？", admin.id, "test")
    print(f"意图：{result['intent']}")
    print(f"回复：{result['answer']}")
