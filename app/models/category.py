"""
分类模型模块
"""
from datetime import datetime
from app.extensions import db


# 预设系统分类
SYSTEM_CATEGORIES = {
    'income': [
        {'name': '工资', 'icon': 'fa-money-bill-wave', 'color': '#28a745'},
        {'name': '奖金', 'icon': 'fa-gift', 'color': '#20c997'},
        {'name': '投资收益', 'icon': 'fa-chart-line', 'color': '#17a2b8'},
        {'name': '兼职收入', 'icon': 'fa-briefcase', 'color': '#007bff'},
        {'name': '其他收入', 'icon': 'fa-wallet', 'color': '#6c757d'},
    ],
    'expense': [
        {'name': '餐饮', 'icon': 'fa-utensils', 'color': '#dc3545'},
        {'name': '购物', 'icon': 'fa-shopping-cart', 'color': '#fd7e14'},
        {'name': '交通', 'icon': 'fa-car', 'color': '#ffc107'},
        {'name': '娱乐', 'icon': 'fa-film', 'color': '#e83e8c'},
        {'name': '居住', 'icon': 'fa-home', 'color': '#6f42c1'},
        {'name': '医疗', 'icon': 'fa-heartbeat', 'color': '#20c997'},
        {'name': '教育', 'icon': 'fa-graduation-cap', 'color': '#007bff'},
        {'name': '通讯', 'icon': 'fa-phone', 'color': '#17a2b8'},
        {'name': '其他支出', 'icon': 'fa-receipt', 'color': '#6c757d'},
    ]
}


class Category(db.Model):
    """分类模型"""
    __tablename__ = 'category'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True, index=True)
    name = db.Column(db.String(50), nullable=False)
    type = db.Column(db.String(10), nullable=False)  # 'income' or 'expense'
    icon = db.Column(db.String(50), default='fa-folder')
    color = db.Column(db.String(20), default='#6c757d')
    is_system = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系 - 使用 back_populates 避免冲突
    transactions = db.relationship('Transaction', back_populates='category', lazy='dynamic')
    budgets = db.relationship('Budget', back_populates='category', lazy='dynamic')
    reminders = db.relationship('BillReminder', back_populates='category', lazy='dynamic')
    
    def get_transaction_count(self, year=None, month=None):
        """获取交易数量"""
        from app.models.transaction import Transaction
        query = self.transactions
        if year:
            query = query.filter(db.extract('year', Transaction.date) == year)
            if month:
                query = query.filter(db.extract('month', Transaction.date) == month)
        return query.count()
    
    def get_total_amount(self, year=None, month=None):
        """获取总金额"""
        from app.models.transaction import Transaction
        query = self.transactions
        if year:
            query = query.filter(db.extract('year', Transaction.date) == year)
            if month:
                query = query.filter(db.extract('month', Transaction.date) == month)
        return db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.category_id == self.id
        ).scalar() or 0
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'icon': self.icon,
            'color': self.color,
            'is_system': self.is_system
        }
    
    def __repr__(self):
        return f'<Category {self.name} ({self.type})>'
    
    @classmethod
    def get_system_categories(cls, type=None):
        """获取系统分类"""
        if type:
            return SYSTEM_CATEGORIES.get(type, [])
        return SYSTEM_CATEGORIES
