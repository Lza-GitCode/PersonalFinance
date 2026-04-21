"""
个人财务管理系统 - 应用工厂模块
"""
import os
from flask import Flask
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 从 extensions 导入 db 实例
from app.extensions import db, login_manager, csrf, migrate


def create_app(config_name='development'):
    """应用工厂函数"""
    app = Flask(__name__)

    # 加载配置
    app.config.from_object(f'app.config.{config_name.capitalize()}Config')
    app.config.from_envvar('FINANCE_SETTINGS', silent=True)

    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)

    # 配置登录管理器
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录以访问此页面'
    login_manager.login_message_category = 'warning'

    # 注册 user_loader
    from app.models.user import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # 注册蓝图
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.transactions import transactions_bp
    from app.routes.categories import categories_bp
    from app.routes.budgets import budgets_bp
    from app.routes.reminders import reminders_bp
    from app.routes.reports import reports_bp
    from app.routes.api import api_bp
    from app.ai.routes import ai_bp
    from app.ai.settings_routes import ai_settings_bp

    # 豁免 AI API 的 CSRF（在注册前）
    csrf.exempt(ai_bp)

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp)
    app.register_blueprint(transactions_bp, url_prefix='/transactions')
    app.register_blueprint(categories_bp, url_prefix='/categories')
    app.register_blueprint(budgets_bp, url_prefix='/budgets')
    app.register_blueprint(reminders_bp, url_prefix='/reminders')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(ai_bp, url_prefix='/ai')
    app.register_blueprint(ai_settings_bp, url_prefix='/ai_settings')

    # 注册错误处理器
    register_error_handlers(app)

    # 创建数据库表
    with app.app_context():
        db.create_all()

    return app


def register_error_handlers(app):
    """注册错误处理器"""
    from flask import render_template

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500
