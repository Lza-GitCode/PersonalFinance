"""
交易记录模型模块
"""
from datetime import datetime
from app.extensions import db


class Transaction(db.Model):
    """交易记录模型"""
    __tablename__ = 'transaction'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    type = db.Column(db.String(10), nullable=False, index=True)  # 'income' or 'expense'
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 索引
    __table_args__ = (
        db.Index('idx_user_date', 'user_id', 'date'),
        db.Index('idx_user_type', 'user_id', 'type'),
    )

    # 关系 - 使用 back_populates
    category = db.relationship('Category', back_populates='transactions')

    def __repr__(self):
        return f'<Transaction {self.type} {self.amount} on {self.date}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'amount': float(self.amount),
            'type': self.type,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'date': self.date.strftime('%Y-%m-%d') if self.date else None,
            'description': self.description,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
    
    @classmethod
    def get_monthly_summary(cls, user_id, year, month):
        """获取月度汇总"""
        from sqlalchemy import func
        
        # 收入汇总
        income = db.session.query(func.sum(cls.amount)).filter(
            cls.user_id == user_id,
            cls.type == 'income',
            db.extract('year', cls.date) == year,
            db.extract('month', cls.date) == month
        ).scalar() or 0
        
        # 支出汇总
        expense = db.session.query(func.sum(cls.amount)).filter(
            cls.user_id == user_id,
            cls.type == 'expense',
            db.extract('year', cls.date) == year,
            db.extract('month', cls.date) == month
        ).scalar() or 0
        
        return {
            'income': float(income),
            'expense': float(expense),
            'balance': float(income) - float(expense)
        }
    
    @classmethod
    def get_category_breakdown(cls, user_id, year, month, type='expense'):
        """获取分类统计"""
        from sqlalchemy import func
        
        results = db.session.query(
            cls.category_id,
            db.func.sum(cls.amount).label('total')
        ).filter(
            cls.user_id == user_id,
            cls.type == type,
            db.extract('year', cls.date) == year,
            db.extract('month', cls.date) == month
        ).group_by(cls.category_id).all()
        
        return [{'category_id': r.category_id, 'total': float(r.total)} for r in results]
    
    @classmethod
    def get_trend_data(cls, user_id, year, months=12, type=None):
        """获取趋势数据"""
        from sqlalchemy import func
        
        query = db.session.query(
            db.extract('month', cls.date).label('month'),
            func.sum(cls.amount).label('total')
        ).filter(
            cls.user_id == user_id,
            db.extract('year', cls.date) == year
        )
        
        if type:
            query = query.filter(cls.type == type)
        
        results = query.group_by(
            db.extract('month', cls.date)
        ).order_by(
            db.extract('month', cls.date)
        ).all()
        
        # 填充缺失的月份
        trend_data = {str(i): 0 for i in range(1, 13)}
        for r in results:
            trend_data[str(int(r.month))] = float(r.total)
        
        return trend_data
