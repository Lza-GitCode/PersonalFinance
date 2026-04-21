"""
测试智能记账功能
"""
from app import create_app, db
from app.models.user import User
from app.ai.smart_record import SmartRecordProcessor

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
    
    print(f"使用用户 ID: {user.id}")
    print()
    
    # 测试智能记账
    processor = SmartRecordProcessor()
    
    # 测试用例
    test_cases = [
        "今天在拼多多花 15.38 元买面包",
        "刚才在美团花了 35 元点外卖",
        "收到工资 5000 元",
        "滴滴打车花了 25.5 元"
    ]
    
    for text in test_cases:
        print(f"输入：{text}")
        print("-" * 50)
        
        # 解析
        data = processor.parse_transaction(text)
        print(f"解析结果：")
        print(f"  类型：{data['type']}")
        print(f"  金额：¥{data['amount']}")
        print(f"  分类：{data['category']}")
        print(f"  平台：{data['platform']}")
        print(f"  描述：{data['description']}")
        
        # 创建交易
        if data['is_transaction'] and data['amount']:
            success, msg = processor.create_transaction(user.id, data)
            print(f"  结果：{msg}")
            
            # 获取摘要
            summary = processor.get_summary(user.id)
            print(f"\n  本月财务情况:")
            print(f"    收入：¥{summary['income']:.2f}")
            print(f"    支出：¥{summary['expense']:.2f}")
            print(f"    结余：¥{summary['balance']:.2f}")
        
        print()
        print("=" * 50)
        print()
    
    db.session.commit()
    print("✅ 测试完成！")
