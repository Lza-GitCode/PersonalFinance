"""详细测试登录"""
from app import create_app, db
from app.models.user import User

app = create_app()

with app.test_client() as c:
    # 先检查用户是否存在
    with app.app_context():
        admin = User.query.filter_by(username='admin').first()
        print(f"Admin 用户：{admin.username if admin else 'NOT FOUND'}")
        print(f"Admin ID: {admin.id if admin else 'None'}")
        if admin:
            print(f"密码验证：{admin.check_password('123456')}")
    
    # 测试登录 - 带 CSRF token
    rv = c.get('/auth/login')
    csrf_token = None
    for line in rv.data.decode().split('\n'):
        if 'csrf_token' in line:
            start = line.find('value="') + 7
            end = line.find('"', start)
            csrf_token = line[start:end]
            break
    
    print(f"\nCSRF Token: {csrf_token[:20] if csrf_token else 'NOT FOUND'}...")
    
    # 登录
    login_data = {
        'csrf_token': csrf_token,
        'login_id': 'admin',
        'password': '123456',
        'submit': '登录'
    }
    
    rv = c.post('/auth/login', data=login_data, follow_redirects=True)
    print(f"\n登录状态：{rv.status_code}")
    print(f"最终 URL: {rv.request.path}")
    
    if rv.status_code == 200:
        print("✅ 登录成功!")
    else:
        print("❌ 登录失败")
