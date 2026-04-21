"""
统计报表路由模块
"""
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.models.transaction import Transaction
from app.models.category import Category
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

reports_bp = Blueprint('reports', __name__, template_folder='../templates/reports')


@reports_bp.route('/')
@login_required
def index():
    """报表首页 - 跳转到分析页面"""
    return redirect(url_for('reports.analysis'))


@reports_bp.route('/analysis')
@login_required
def analysis():
    """统计分析"""
    now = datetime.utcnow()
    current_year = now.year
    current_month = now.month
    
    # 获取年份和月份参数
    year = request.args.get('year', current_year, type=int)
    month = request.args.get('month', current_month, type=int)
    
    # 获取月度汇总
    monthly_summary = Transaction.get_monthly_summary(current_user.id, year, month)
    
    # 获取分类统计
    expense_breakdown = Transaction.get_category_breakdown(
        current_user.id, year, month, type='expense'
    )
    income_breakdown = Transaction.get_category_breakdown(
        current_user.id, year, month, type='income'
    )
    
    # 获取分类详情
    expense_categories = []
    for item in expense_breakdown:
        category = Category.query.get(item['category_id'])
        if category:
            expense_categories.append({
                'category_id': category.id,
                'name': category.name,
                'icon': category.icon,
                'color': category.color,
                'total': item['total']
            })
    
    income_categories = []
    for item in income_breakdown:
        category = Category.query.get(item['category_id'])
        if category:
            income_categories.append({
                'category_id': category.id,
                'name': category.name,
                'icon': category.icon,
                'color': category.color,
                'total': item['total']
            })
    
    # 获取年度趋势数据
    expense_trend = Transaction.get_trend_data(
        current_user.id, year, type='expense'
    )
    income_trend = Transaction.get_trend_data(
        current_user.id, year, type='income'
    )
    
    # 获取最近 6 个月的数据
    six_months_data = []
    for i in range(5, -1, -1):
        date = now - relativedelta(months=i)
        y = date.year
        m = date.month
        summary = Transaction.get_monthly_summary(current_user.id, y, m)
        six_months_data.append({
            'month': f'{y}年{m}月',
            'income': summary['income'],
            'expense': summary['expense'],
            'balance': summary['balance']
        })
    
    return render_template(
        'reports/analysis.html',
        year=year,
        month=month,
        monthly_summary=monthly_summary,
        expense_categories=expense_categories,
        income_categories=income_categories,
        expense_trend=expense_trend,
        income_trend=income_trend,
        six_months_data=six_months_data,
        years=range(2020, 2031)
    )


@reports_bp.route('/trend')
@login_required
def trend():
    """趋势分析"""
    now = datetime.utcnow()
    year = request.args.get('year', now.year, type=int)
    
    # 获取趋势数据
    expense_trend = Transaction.get_trend_data(current_user.id, year, type='expense')
    income_trend = Transaction.get_trend_data(current_user.id, year, type='income')
    
    # 获取每月余额
    balance_trend = {}
    for i in range(1, 13):
        expense = float(expense_trend.get(str(i), 0))
        income = float(income_trend.get(str(i), 0))
        balance_trend[str(i)] = income - expense
    
    return render_template(
        'reports/trend.html',
        year=year,
        expense_trend=expense_trend,
        income_trend=income_trend,
        balance_trend=balance_trend,
        years=range(2020, 2031)
    )


@reports_bp.route('/category')
@login_required
def category_report():
    """分类统计报表"""
    now = datetime.utcnow()
    year = request.args.get('year', now.year, type=int)
    
    # 获取所有分类
    categories = Category.query.filter(
        Category.user_id == current_user.id,
        Category.type == 'expense'
    ).all()
    
    # 获取系统分类
    system_categories = Category.query.filter_by(user_id=None, type='expense').all()
    all_categories = categories + system_categories
    
    # 计算每个分类的年度总支出
    category_data = []
    for cat in all_categories:
        total = cat.get_total_amount(year=year)
        if total > 0:
            category_data.append({
                'category': cat,
                'total': total
            })
    
    # 按金额排序
    category_data.sort(key=lambda x: x['total'], reverse=True)
    
    return render_template(
        'reports/category.html',
        year=year,
        category_data=category_data,
        years=range(2020, 2031)
    )


@reports_bp.route('/monthly')
@login_required
def monthly_report():
    """月度报表"""
    now = datetime.utcnow()
    year = request.args.get('year', now.year, type=int)
    
    # 获取每个月的汇总数据
    monthly_data = []
    for month in range(1, 13):
        summary = Transaction.get_monthly_summary(current_user.id, year, month)
        monthly_data.append({
            'month': month,
            'income': summary['income'],
            'expense': summary['expense'],
            'balance': summary['balance']
        })
    
    # 年度汇总
    total_income = sum(m['income'] for m in monthly_data)
    total_expense = sum(m['expense'] for m in monthly_data)
    total_balance = total_income - total_expense
    
    return render_template(
        'reports/monthly.html',
        year=year,
        monthly_data=monthly_data,
        total_income=total_income,
        total_expense=total_expense,
        total_balance=total_balance,
        years=range(2020, 2031)
    )
