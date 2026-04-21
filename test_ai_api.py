"""测试 AI API"""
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
    print(f"登录状态：{rv.status_code}")
    
    # 测试 AI API - 简单问题
    print("\n--- 测试 1: 简单问题 ---")
    rv = c.post('/ai/api/chat', json={
        'message': '你好',
        'session_id': 'test'
    })
    print(f"状态码：{rv.status_code}")
    if rv.status_code == 200:
        data = rv.get_json()
        print(f"回复：{data['data']['answer'][:100]}")
    else:
        print(f"错误：{rv.data[:200]}")
    
    # 测试 AI API - LLM 问题
    print("\n--- 测试 2: LLM 问题 ---")
    rv = c.post('/ai/api/chat', json={
        'message': '帮我分析这个月的消费习惯',
        'session_id': 'test'
    })
    print(f"状态码：{rv.status_code}")
    if rv.status_code == 200:
        data = rv.get_json()
        print(f"回复：{data['data']['answer'][:200]}")
        print(f"意图：{data['data']['intent']}")
    else:
        print(f"错误：{rv.data[:200]}")
