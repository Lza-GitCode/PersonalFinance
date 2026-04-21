"""
账单提醒模型模块
"""
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from app.extensions import db


# 频率选项
FREQUENCY_OPTIONS = {
    'daily': '每天',
    'weekly': '每周',
    'monthly': '每月',
    'yearly': '每年',
    'once': '一次性'
}


class BillReminder(db.Model):
    """账单提醒模型"""
    __tablename__ = 'bill_reminder'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False, index=True)
    frequency = db.Column(db.String(20), nullable=False, default='monthly')
    day_of_month = db.Column(db.Integer, nullable=True)  # 1-31, 仅月度/年度频率
    day_of_week = db.Column(db.Integer, nullable=True)  # 0-6, 仅周频率
    next_due_date = db.Column(db.Date, nullable=False, index=True)
    last_paid_date = db.Column(db.Date, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    notify_days_before = db.Column(db.Integer, default=3)  # 提前几天通知
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系 - 使用 back_populates 避免冲突
    category = db.relationship('Category', back_populates='reminders')
    
    def mark_as_paid(self, paid_date=None):
        """标记为已支付"""
        if paid_date is None:
            paid_date = datetime.utcnow().date()
        
        self.last_paid_date = paid_date
        self.calculate_next_due()
        db.session.commit()
    
    def calculate_next_due(self):
        """计算下次到期日"""
        if self.frequency == 'once':
            self.is_active = False
            return
        
        current = self.next_due_date
        
        if self.frequency == 'daily':
            self.next_due_date = current + timedelta(days=1)
        elif self.frequency == 'weekly':
            self.next_due_date = current + timedelta(weeks=1)
        elif self.frequency == 'monthly':
            self.next_due_date = current + relativedelta(months=1)
        elif self.frequency == 'yearly':
            self.next_due_date = current + relativedelta(years=1)
    
    def is_due(self):
        """检查是否到期"""
        today = datetime.utcnow().date()
        return today >= self.next_due_date
    
    def is_overdue(self):
        """检查是否逾期"""
        today = datetime.utcnow().date()
        return today > self.next_due_date
    
    def days_until_due(self):
        """距离到期还有几天"""
        today = datetime.utcnow().date()
        delta = self.next_due_date - today
        return delta.days
    
    def should_notify(self):
        """检查是否应该发送通知"""
        if not self.is_active:
            return False
        
        days = self.days_until_due()
        return 0 <= days <= self.notify_days_before
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'amount': float(self.amount),
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'frequency': self.frequency,
            'frequency_label': FREQUENCY_OPTIONS.get(self.frequency, self.frequency),
            'day_of_month': self.day_of_month,
            'next_due_date': self.next_due_date.strftime('%Y-%m-%d') if self.next_due_date else None,
            'last_paid_date': self.last_paid_date.strftime('%Y-%m-%d') if self.last_paid_date else None,
            'is_active': self.is_active,
            'notify_days_before': self.notify_days_before,
            'is_due': self.is_due(),
            'is_overdue': self.is_overdue(),
            'days_until_due': self.days_until_due()
        }
    
    def __repr__(self):
        return f'<BillReminder {self.name} - Next: {self.next_due_date}>'
    
    @classmethod
    def get_due_reminders(cls, user_id):
        """获取到期的提醒"""
        today = datetime.utcnow().date()
        return cls.query.filter_by(
            user_id=user_id,
            is_active=True
        ).filter(
            cls.next_due_date <= today
        ).order_by(cls.next_due_date).all()
    
    @classmethod
    def get_upcoming_reminders(cls, user_id, days=7):
        """获取即将到来的提醒"""
        today = datetime.utcnow().date()
        future_date = today + timedelta(days=days)
        return cls.query.filter_by(
            user_id=user_id,
            is_active=True
        ).filter(
            cls.next_due_date > today,
            cls.next_due_date <= future_date
        ).order_by(cls.next_due_date).all()
