"""测试脚本"""
from app import create_app, db
from app.models.user import User

app = create_app()

with app.test_client() as c:
    # 测试首页
    rv = c.get('/')
    print(f"首页状态：{rv.status_code}")
    
    # 测试登录页
    rv = c.get('/auth/login')
    print(f"登录页状态：{rv.status_code}")
    
    # 测试 dashboard（应该重定向到登录）
    rv = c.get('/dashboard', follow_redirects=True)
    print(f"Dashboard 状态：{rv.status_code}")
    
    # 测试登录
    rv = c.post('/auth/login', data={
        'login_id': 'admin',
        'password': '123456'
    }, follow_redirects=True)
    print(f"登录状态：{rv.status_code}")
    print(f"登录后 URL: {rv.request.path}")
    
    # 再次测试 dashboard
    rv = c.get('/dashboard')
    print(f"登录后 Dashboard 状态：{rv.status_code}")
    if rv.status_code == 500:
        print("❌ Dashboard 500 错误!")
