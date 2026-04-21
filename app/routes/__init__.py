"""
路由模块
"""
from app.routes.auth import auth_bp
from app.routes.main import main_bp
from app.routes.transactions import transactions_bp
from app.routes.categories import categories_bp
from app.routes.budgets import budgets_bp
from app.routes.reminders import reminders_bp
from app.routes.reports import reports_bp
from app.routes.api import api_bp

__all__ = [
    'auth_bp',
    'main_bp',
    'transactions_bp',
    'categories_bp',
    'budgets_bp',
    'reminders_bp',
    'reports_bp',
    'api_bp'
]
