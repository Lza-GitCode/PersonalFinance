#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试扩展的 AI 对话规则"""

from app import create_app
import json

app = create_app()

with app.test_client() as c:
    # 登录
    rv = c.get('/auth/login')
    csrf_token = None
    for line in rv.data.decode().split('\n'):
        if 'csrf_token' in line:
            start = line.find('value="') + 7
            end = line.find('"', start)
            csrf_token = line[start:end]
            break

    c.post('/auth/login', data={
        'csrf_token': csrf_token,
        'login_id': 'admin',
        'password': '123456',
        'submit': '登录'
    }, follow_redirects=True)

    # 测试用例分类
    test_categories = {
        "问候类": [
            "你好",
            "您好",
            "hello",
            "在吗",
            "早上好",
        ],
        "感谢类": [
            "谢谢",
            "非常感谢",
            "多谢",
        ],
        "告别类": [
            "再见",
            "拜拜",
            "去睡觉了",
        ],
        "帮助类": [
            "帮助",
            "你能做什么",
            "怎么用",
        ],
        "查询支出": [
            "这个月花了多少钱",
            "本月支出多少",
            "花了多少钱",
        ],
        "查询收入": [
            "我的收入是多少",
            "这个月赚了多少",
            "收入多少",
        ],
        "查询结余": [
            "还剩多少钱",
            "结余多少",
            "余额多少",
        ],
        "分类查询": [
            "餐饮支出了多少",
            "购物花了多少钱",
        ],
        "对比查询": [
            "比上个月多了吗",
            "这个月和上个月对比",
        ],
        "预算建议": [
            "预算建议",
            "怎么省钱",
            "如何理财",
        ],
        "情绪表达": [
            "今天好开心",
            "好累啊",
            "很郁闷",
        ],
        "闲聊": [
            "今天天气怎么样",
            "你会什么",
        ],
        "智能记账": [
            "今天吃饭花了 100 元",
            "记录支出：购物 200 元",
        ],
    }

    print("=" * 60)
    print("       AI 对话规则测试")
    print("=" * 60)
    
    total = 0
    success = 0
    
    for category, messages in test_categories.items():
        print(f"\n【{category}】")
        print("-" * 40)
        
        for message in messages:
            rv = c.post('/ai/api/chat', json={
                'message': message,
                'session_id': 'test'
            })
            
            total += 1
            if rv.status_code == 200:
                success += 1
                data = rv.get_json()
                intent = data['data'].get('intent', 'unknown')
                answer = data['data'].get('answer', '')[:60].replace('\n', ' ')
                print(f"  ✓ '{message}'")
                print(f"    意图：{intent}")
                print(f"    回复：{answer}...")
            else:
                print(f"  ✗ '{message}' - 错误：{rv.status_code}")
    
    print("\n" + "=" * 60)
    print(f"测试完成：{success}/{total} 成功")
    print("=" * 60)
