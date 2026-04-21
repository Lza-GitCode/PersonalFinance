"""
数据模型模块
"""
from app.extensions import db
from app.models.user import User, UserProfile
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.budget import Budget
from app.models.reminder import BillReminder
from app.models.ai_models import AIConversation, AIUserConfig, AIAlertConfig, AIRecommendation

__all__ = [
    'db',
    'User',
    'UserProfile',
    'Category',
    'Transaction',
    'Budget',
    'BillReminder',
    'AIConversation',
    'AIUserConfig',
    'AIAlertConfig',
    'AIRecommendation'
]
