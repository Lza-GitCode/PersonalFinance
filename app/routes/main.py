"""
主页面路由模块
"""
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from datetime import datetime
from app.models.transaction import Transaction
from app.models.budget import Budget
from app.models.reminder import BillReminder

main_bp = Blueprint('main', __name__, template_folder='../templates/main')


@main_bp.route('/')
def index():
    """首页"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('main/index.html')


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """仪表盘"""
    now = datetime.utcnow()
    current_year = now.year
    current_month = now.month
    
    # 获取月度汇总
    monthly_summary = Transaction.get_monthly_summary(
        current_user.id, current_year, current_month
    )
    
    # 获取最近交易
    recent_transactions = Transaction.query.filter_by(
        user_id=current_user.id
    ).order_by(Transaction.date.desc(), Transaction.created_at.desc()).limit(10).all()
    
    # 获取预算状态
    budgets = Budget.query.filter_by(
        user_id=current_user.id,
        year=current_year,
        month=current_month,
        period='monthly'
    ).all()
    
    # 获取到期提醒
    due_reminders = BillReminder.get_due_reminders(current_user.id)
    upcoming_reminders = BillReminder.get_upcoming_reminders(current_user.id)
    
    return render_template(
        'main/dashboard.html',
        monthly_summary=monthly_summary,
        recent_transactions=recent_transactions,
        budgets=budgets,
        due_reminders=due_reminders,
        upcoming_reminders=upcoming_reminders,
        current_year=current_year,
        current_month=current_month
    )
