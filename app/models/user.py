"""
用户模型模块
"""
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


class User(UserMixin, db.Model):
    """用户模型"""
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    wechat_openid = db.Column(db.String(100), unique=True, nullable=True, index=True)
    qq_openid = db.Column(db.String(100), unique=True, nullable=True, index=True)
    face_encoding = db.Column(db.Text, nullable=True)  # 存储人脸特征数据
    theme = db.Column(db.String(20), default='light')  # 主题：light/dark
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    # 关系
    profile = db.relationship('UserProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    categories = db.relationship('Category', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    budgets = db.relationship('Budget', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    reminders = db.relationship('BillReminder', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """设置密码哈希"""
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def update_last_login(self):
        """更新最后登录时间"""
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    def set_theme(self, theme):
        """设置用户主题"""
        self.theme = theme
        db.session.commit()
    
    def get_total_income(self, year=None, month=None):
        """获取总收入"""
        from app.models.transaction import Transaction
        query = self.transactions.filter_by(type='income')
        if year:
            query = query.filter(db.extract('year', Transaction.date) == year)
            if month:
                query = query.filter(db.extract('month', Transaction.date) == month)
        return db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.user_id == self.id,
            Transaction.type == 'income'
        ).scalar() or 0
    
    def get_total_expense(self, year=None, month=None):
        """获取总支出"""
        from app.models.transaction import Transaction
        query = self.transactions.filter_by(type='expense')
        if year:
            query = query.filter(db.extract('year', Transaction.date) == year)
            if month:
                query = query.filter(db.extract('month', Transaction.date) == month)
        return db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.user_id == self.id,
            Transaction.type == 'expense'
        ).scalar() or 0
    
    def __repr__(self):
        return f'<User {self.username}>'


class UserProfile(db.Model):
    """用户资料模型"""
    __tablename__ = 'user_profile'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    avatar = db.Column(db.String(255), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    currency = db.Column(db.String(10), default='CNY')
    timezone = db.Column(db.String(50), default='Asia/Shanghai')
    
    def __repr__(self):
        return f'<UserProfile {self.user_id}>'
