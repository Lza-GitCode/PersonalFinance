"""
API 路由模块
"""
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.budget import Budget
from app.models.reminder import BillReminder
from app.utils.export import export_to_csv, export_to_excel
from datetime import datetime

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/transactions')
@login_required
def get_transactions():
    """获取交易列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Transaction.query.filter_by(user_id=current_user.id)
    
    # 筛选
    trans_type = request.args.get('type')
    if trans_type:
        query = query.filter_by(type=trans_type)
    
    category_id = request.args.get('category_id', type=int)
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    transactions = query.order_by(
        Transaction.date.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'items': [t.to_dict() for t in transactions.items],
        'total': transactions.total,
        'pages': transactions.pages,
        'current_page': page
    })


@api_bp.route('/transactions/<int:id>')
@login_required
def get_transaction(id):
    """获取单个交易"""
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first()
    if not transaction:
        return jsonify({'error': '交易不存在'}), 404
    return jsonify(transaction.to_dict())


@api_bp.route('/categories')
@login_required
def get_categories():
    """获取分类列表"""
    trans_type = request.args.get('type')
    
    query = Category.query.filter(
        (Category.user_id == current_user.id) | (Category.user_id.is_(None))
    )
    
    if trans_type:
        query = query.filter_by(type=trans_type)
    
    categories = query.all()
    return jsonify([c.to_dict() for c in categories])


@api_bp.route('/budgets')
@login_required
def get_budgets():
    """获取预算列表"""
    year = request.args.get('year', datetime.utcnow().year, type=int)
    month = request.args.get('month', datetime.utcnow().month, type=int)
    
    budgets = Budget.query.filter_by(
        user_id=current_user.id,
        year=year,
        month=month,
        period='monthly'
    ).all()
    
    return jsonify([b.to_dict() for b in budgets])


@api_bp.route('/reminders')
@login_required
def get_reminders():
    """获取提醒列表"""
    reminders = BillReminder.query.filter_by(
        user_id=current_user.id
    ).order_by(BillReminder.next_due_date).all()
    
    return jsonify([r.to_dict() for r in reminders])


@api_bp.route('/reports/summary')
@login_required
def get_summary():
    """获取汇总报告"""
    now = datetime.utcnow()
    year = request.args.get('year', now.year, type=int)
    month = request.args.get('month', now.month, type=int)
    
    summary = Transaction.get_monthly_summary(current_user.id, year, month)
    
    return jsonify({
        'year': year,
        'month': month,
        **summary
    })


@api_bp.route('/reports/trend')
@login_required
def get_trend():
    """获取趋势数据"""
    year = request.args.get('year', datetime.utcnow().year, type=int)
    
    expense_trend = Transaction.get_trend_data(current_user.id, year, type='expense')
    income_trend = Transaction.get_trend_data(current_user.id, year, type='income')
    
    return jsonify({
        'year': year,
        'expense': expense_trend,
        'income': income_trend
    })


@api_bp.route('/reports/category')
@login_required
def get_category_report():
    """获取分类统计"""
    year = request.args.get('year', datetime.utcnow().year, type=int)
    month = request.args.get('month', datetime.utcnow().month, type=int)
    trans_type = request.args.get('type', 'expense')
    
    breakdown = Transaction.get_category_breakdown(
        current_user.id, year, month, type=trans_type
    )
    
    # 添加分类名称
    result = []
    for item in breakdown:
        category = Category.query.get(item['category_id'])
        if category:
            result.append({
                'category_id': category.id,
                'name': category.name,
                'icon': category.icon,
                'color': category.color,
                'total': item['total']
            })
    
    return jsonify(result)


@api_bp.route('/export/csv')
@login_required
def export_csv():
    """导出 CSV"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Transaction.query.filter_by(user_id=current_user.id)
    
    if start_date:
        query = query.filter(Transaction.date >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(Transaction.date <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    transactions = query.order_by(Transaction.date.desc()).all()
    
    return export_to_csv(transactions)


@api_bp.route('/export/excel')
@login_required
def export_excel():
    """导出 Excel"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Transaction.query.filter_by(user_id=current_user.id)
    
    if start_date:
        query = query.filter(Transaction.date >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(Transaction.date <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    transactions = query.order_by(Transaction.date.desc()).all()
    
    return export_to_excel(transactions)
