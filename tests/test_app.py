"""
个人财务管理系统 - 测试模块
"""
import pytest
from app import create_app, db
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction
from datetime import date, datetime


@pytest.fixture
def app():
    """创建测试应用"""
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()


@pytest.fixture
def authenticated_client(app):
    """创建已认证的测试客户端"""
    client = app.test_client()
    
    with app.app_context():
        # 创建测试用户
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
    
    # 登录
    client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'password123'
    }, follow_redirects=True)
    
    return client


class TestAuth:
    """认证测试"""
    
    def test_login_page(self, client):
        """测试登录页面"""
        response = client.get('/auth/login')
        assert response.status_code == 200
        assert b'登录' in response.data
    
    def test_register_page(self, client):
        """测试注册页面"""
        response = client.get('/auth/register')
        assert response.status_code == 200
        assert b'注册' in response.data
    
    def test_user_registration(self, client):
        """测试用户注册"""
        response = client.post('/auth/register', data={
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'password123',
            'confirm_password': 'password123'
        }, follow_redirects=True)
        assert response.status_code == 200
    
    def test_user_login(self, client, app):
        """测试用户登录"""
        with app.app_context():
            user = User(username='testuser', email='test@example.com')
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
        
        response = client.post('/auth/login', data={
            'username': 'testuser',
            'password': 'password123'
        }, follow_redirects=True)
        assert response.status_code == 200


class TestTransactions:
    """交易记录测试"""
    
    def test_transactions_list_requires_login(self, client):
        """测试交易列表需要登录"""
        response = client.get('/transactions/', follow_redirects=True)
        assert b'请先登录' in response.data
    
    def test_create_transaction(self, authenticated_client, app):
        """测试创建交易"""
        with app.app_context():
            # 创建分类
            category = Category(
                name='测试分类',
                type='expense',
                user_id=None,
                is_system=True
            )
            db.session.add(category)
            db.session.commit()
            
            # 创建交易
            response = authenticated_client.post('/transactions/new', data={
                'type': 'expense',
                'amount': '100.00',
                'category_id': category.id,
                'date': '2024-01-01',
                'description': '测试交易'
            }, follow_redirects=True)
            
            assert response.status_code == 200
            
            # 验证交易已创建
            transaction = Transaction.query.filter_by(
                user_id=1,
                amount=100.00
            ).first()
            assert transaction is not None


class TestModels:
    """模型测试"""
    
    def test_user_password_hashing(self, app):
        """测试密码哈希"""
        with app.app_context():
            user = User(username='testuser', email='test@example.com')
            user.set_password('password123')
            
            assert user.check_password('password123')
            assert not user.check_password('wrongpassword')
    
    def test_transaction_methods(self, app):
        """测试交易模型方法"""
        with app.app_context():
            # 创建用户
            user = User(username='testuser', email='test@example.com')
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            # 创建分类
            category = Category(name='测试', type='expense', user_id=None)
            db.session.add(category)
            db.session.commit()
            
            # 创建交易
            transaction = Transaction(
                user_id=user.id,
                amount=100.00,
                type='expense',
                category_id=category.id,
                date=date.today()
            )
            db.session.add(transaction)
            db.session.commit()
            
            # 测试 to_dict
            data = transaction.to_dict()
            assert data['amount'] == 100.00
            assert data['type'] == 'expense'


if __name__ == '__main__':
    pytest.main()
