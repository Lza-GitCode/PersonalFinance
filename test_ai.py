"""测试 AI 功能"""
from app import create_app, db
from app.models.user import User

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
    
    # 登录
    login_data = {
        'csrf_token': csrf_token,
        'login_id': 'admin',
        'password': '123456',
        'submit': '登录'
    }
    rv = c.post('/auth/login', data=login_data, follow_redirects=True)
    print(f"登录状态：{rv.status_code}")
    
    # 测试 AI 聊天 - 简单问题（本地处理）
    print("\n--- 测试 1: 简单查询（本地引擎） ---")
    rv = c.post('/ai/api/chat', json={
        'message': '你好',
        'session_id': 'test'
    })
    print(f"状态码：{rv.status_code}")
    if rv.status_code == 200:
        data = rv.get_json()
        print(f"回复：{data['data']['answer'][:100]}")
    
    # 测试 AI 聊天 - 复杂问题（LLM 处理）
    print("\n--- 测试 2: 复杂问题（LLM 大模型） ---")
    rv = c.post('/ai/api/chat', json={
        'message': '帮我分析一下我的消费习惯，有什么建议？',
        'session_id': 'test'
    })
    print(f"状态码：{rv.status_code}")
    if rv.status_code == 200:
        data = rv.get_json()
        print(f"回复：{data['data']['answer'][:200]}")
        print(f"使用模型：{data['data'].get('model', '本地引擎')}")
    
    # 测试 AI 设置
    print("\n--- 测试 3: AI 设置页面 ---")
    rv = c.get('/ai_settings/settings')
    print(f"状态码：{rv.status_code}")
    
    print("\n✅ 所有 AI 功能测试完成!")
