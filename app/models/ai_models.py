"""
AI 相关数据模型
"""
from datetime import datetime
from app.extensions import db


class AIConversation(db.Model):
    """AI 对话记录"""
    __tablename__ = 'ai_conversation'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    session_id = db.Column(db.String(100), nullable=True, index=True)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    intent = db.Column(db.String(50), nullable=True)
    entities = db.Column(db.Text, nullable=True)  # JSON 字符串
    response_time = db.Column(db.Integer, nullable=True)  # 响应时间 (ms)
    feedback = db.Column(db.Integer, nullable=True)  # 用户反馈 1-5
    is_deleted = db.Column(db.Boolean, default=False)  # 软删除标记
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = db.relationship('User', backref='ai_conversations')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'intent': self.intent,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
    
    def __repr__(self):
        return f'<AIConversation {self.id}>'


class AIUserConfig(db.Model):
    """AI 用户配置"""
    __tablename__ = 'ai_user_config'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    enabled = db.Column(db.Boolean, default=True)
    preferred_language = db.Column(db.String(10), default='zh')
    notification_enabled = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = db.relationship('User', backref='ai_config')
    
    def __repr__(self):
        return f'<AIUserConfig {self.user_id}>'


class AIAlertConfig(db.Model):
    """AI 预警配置"""
    __tablename__ = 'ai_alert_config'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    alert_type = db.Column(db.String(50), nullable=False)  # budget/expense/income
    condition_type = db.Column(db.String(20))  # greater/less/equal
    threshold = db.Column(db.Numeric(12, 2), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=True)
    is_enabled = db.Column(db.Boolean, default=True)
    notify_method = db.Column(db.String(20), default='app')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    user = db.relationship('User', backref='ai_alerts')
    category = db.relationship('Category', backref='ai_alerts')
    
    def __repr__(self):
        return f'<AIAlertConfig {self.id}>'


class AIRecommendation(db.Model):
    """AI 推荐"""
    __tablename__ = 'ai_recommendation'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    rec_type = db.Column(db.String(50), nullable=False)  # budget/save/invest
    title = db.Column(db.String(200))
    content = db.Column(db.Text)
    priority = db.Column(db.Integer, default=5)
    is_read = db.Column(db.Boolean, default=False)
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    user = db.relationship('User', backref='ai_recommendations')
    
    def __repr__(self):
        return f'<AIRecommendation {self.id}>'
