"""
交易记录路由模块
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.transaction import Transaction
from app.models.category import Category
from app.forms.transaction import TransactionForm
from datetime import datetime

transactions_bp = Blueprint('transactions', __name__, template_folder='../templates/transactions')


@transactions_bp.route('/')
@login_required
def index():
    """交易列表"""
    # 获取筛选参数
    page = request.args.get('page', 1, type=int)
    trans_type = request.args.get('type', '')
    category_id = request.args.get('category', type=int)
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    # 基础查询
    query = Transaction.query.filter_by(user_id=current_user.id)
    
    # 应用筛选
    if trans_type:
        query = query.filter_by(type=trans_type)
    if category_id:
        query = query.filter_by(category_id=category_id)
    if start_date:
        query = query.filter(Transaction.date >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(Transaction.date <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    # 排序和分页
    transactions = query.order_by(
        Transaction.date.desc(),
        Transaction.created_at.desc()
    ).paginate(page=page, per_page=20, error_out=False)
    
    # 获取分类列表用于筛选
    categories = Category.query.filter_by(user_id=current_user.id).all()
    
    return render_template(
        'transactions/list.html',
        transactions=transactions,
        categories=categories,
        trans_type=trans_type,
        category_id=category_id,
        start_date=start_date,
        end_date=end_date
    )


@transactions_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    """创建交易"""
    # 获取用户的分类
    categories = Category.query.filter_by(user_id=current_user.id).all()
    
    # 添加系统分类
    system_categories = Category.query.filter_by(user_id=None).all()
    all_categories = categories + system_categories
    
    form = TransactionForm(categories=all_categories)
    
    if form.validate_on_submit():
        transaction = Transaction(
            user_id=current_user.id,
            type=form.type.data,
            amount=form.amount.data,
            category_id=form.category_id.data,
            date=form.date.data,
            description=form.description.data
        )
        db.session.add(transaction)
        db.session.commit()
        
        flash('交易记录已添加', 'success')
        return redirect(url_for('transactions.index'))
    
    return render_template('transactions/create.html', form=form, categories=all_categories)


@transactions_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """编辑交易"""
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    # 获取分类
    categories = Category.query.filter_by(user_id=current_user.id).all()
    system_categories = Category.query.filter_by(user_id=None).all()
    all_categories = categories + system_categories
    
    form = TransactionForm(obj=transaction, categories=all_categories)
    
    if form.validate_on_submit():
        transaction.type = form.type.data
        transaction.amount = form.amount.data
        transaction.category_id = form.category_id.data
        transaction.date = form.date.data
        transaction.description = form.description.data
        db.session.commit()
        
        flash('交易记录已更新', 'success')
        return redirect(url_for('transactions.index'))
    
    return render_template('transactions/edit.html', form=form, transaction=transaction)


@transactions_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """删除交易"""
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(transaction)
    db.session.commit()
    
    flash('交易记录已删除', 'success')
    return redirect(url_for('transactions.index'))


@transactions_bp.route('/<int:id>')
@login_required
def detail(id):
    """交易详情"""
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    return render_template('transactions/detail.html', transaction=transaction)
