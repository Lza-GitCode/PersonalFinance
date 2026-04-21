"""
Flask 扩展初始化模块
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate

# 数据库实例
db = SQLAlchemy()

# 登录管理器
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = '请先登录以访问此页面'
login_manager.login_message_category = 'warning'

# CSRF 保护
csrf = CSRFProtect()

# 数据库迁移
migrate = Migrate()
