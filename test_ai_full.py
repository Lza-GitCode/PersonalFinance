#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""全面测试 AI API"""

from app import create_app, db
from app.models.user import User
import json

app = create_app()

with app.test_client() as c:
    # 获取 CSRF token
    rv = c.get('/auth/login')
    csrf_token = None
    for line in rv.data.decode().split('\n'):
        if 'csrf_token' in line:
            start = line.find('value="') + 7
            end = line.find('"', start)
            csrf_token = line[start:end]
            break

    # 登录
    login_data = {
        'csrf_token': csrf_token,
        'login_id': 'admin',
        'password': '123456',
        'submit': '登录'
    }
    rv = c.post('/auth/login', data=login_data, follow_redirects=True)
    print(f"✅ 登录状态：{rv.status_code}")

    # 测试用例
    tests = [
        ("问候语", "你好"),
        ("问候语", "您好"),
        ("问候语", "hello"),
        ("查询支出", "我这个月花了多少钱？"),
        ("查询支出", "本月支出多少？"),
        ("查询收入", "我的收入是多少？"),
        ("查询收入", "这个月赚了多少？"),
        ("查询结余", "我还剩多少钱？"),
        ("分类查询", "餐饮支出了多少？"),
        ("消费分析", "帮我分析这个月的消费习惯"),
        ("智能记账", "今天吃饭花了 100 元"),
    ]

    print("\n=== AI API 测试 ===")
    for category, message in tests:
        rv = c.post('/ai/api/chat', json={
            'message': message,
            'session_id': 'test'
        })
        
        if rv.status_code == 200:
            data = rv.get_json()
            intent = data['data'].get('intent', 'unknown')
            answer = data['data'].get('answer', '')[:80].replace('\n', ' ')
            print(f"[{category}] '{message}' -> intent: {intent}")
            print(f"  回复：{answer}...")
        else:
            print(f"[{category}] '{message}' -> 错误：{rv.status_code}")
        print()

    print("=== 测试完成 ===")
