"""
预算模型模块
"""
from datetime import datetime
from app.extensions import db


class Budget(db.Model):
    """预算模型"""
    __tablename__ = 'budget'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=True, index=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    period = db.Column(db.String(20), nullable=False, default='monthly')  # 'monthly' or 'yearly'
    year = db.Column(db.Integer, nullable=False, index=True)
    month = db.Column(db.Integer, nullable=True, index=True)  # 仅月度预算需要
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系 - 使用 back_populates
    category = db.relationship('Category', back_populates='budgets')

    def get_spent(self):
        """获取已花费金额"""
        from app.models.transaction import Transaction
        from sqlalchemy import func
        
        query = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == self.user_id,
            Transaction.type == 'expense',
            db.extract('year', Transaction.date) == self.year
        )
        
        if self.period == 'monthly' and self.month:
            query = query.filter(db.extract('month', Transaction.date) == self.month)
        
        if self.category_id:
            query = query.filter(Transaction.category_id == self.category_id)
        
        result = query.scalar() or 0
        return float(result)
    
    def get_remaining(self):
        """获取剩余金额"""
        return float(self.amount) - self.get_spent()
    
    def is_exceeded(self):
        """检查是否超预算"""
        return self.get_spent() > float(self.amount)
    
    def get_usage_percent(self):
        """获取预算使用百分比"""
        if float(self.amount) == 0:
            return 0
        return (self.get_spent() / float(self.amount)) * 100
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else '总预算',
            'amount': float(self.amount),
            'period': self.period,
            'year': self.year,
            'month': self.month,
            'spent': self.get_spent(),
            'remaining': self.get_remaining(),
            'usage_percent': self.get_usage_percent(),
            'is_exceeded': self.is_exceeded()
        }
    
    def __repr__(self):
        period_str = f'{self.year}年{self.month}月' if self.month else f'{self.year}年'
        category_str = self.category.name if self.category else '总预算'
        return f'<Budget {category_str} {period_str}: {self.amount}>'
    
    @classmethod
    def get_monthly_budget(cls, user_id, year, month, category_id=None):
        """获取月度预算"""
        return cls.query.filter_by(
            user_id=user_id,
            year=year,
            month=month,
            period='monthly',
            category_id=category_id
        ).first()
    
    @classmethod
    def get_yearly_budget(cls, user_id, year, category_id=None):
        """获取年度预算"""
        return cls.query.filter_by(
            user_id=user_id,
            year=year,
            period='yearly',
            category_id=category_id
        ).first()
