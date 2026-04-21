"""
预算管理路由模块
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.budget import Budget
from app.models.category import Category
from app.models.transaction import Transaction
from app.forms.budget import BudgetForm
from datetime import datetime

budgets_bp = Blueprint('budgets', __name__, template_folder='../templates/budgets')


@budgets_bp.route('/')
@login_required
def index():
    """预算列表"""
    now = datetime.utcnow()
    current_year = now.year
    current_month = now.month
    
    # 获取筛选参数
    year = request.args.get('year', current_year, type=int)
    month = request.args.get('month', current_month, type=int)
    
    # 获取月度预算
    budgets = Budget.query.filter_by(
        user_id=current_user.id,
        year=year,
        period='monthly'
    )
    
    if month:
        budgets = budgets.filter_by(month=month)
    
    budgets = budgets.all()
    
    # 获取年度预算
    yearly_budgets = Budget.query.filter_by(
        user_id=current_user.id,
        year=year,
        period='yearly'
    ).all()
    
    return render_template(
        'budgets/manage.html',
        budgets=budgets,
        yearly_budgets=yearly_budgets,
        current_year=year,
        current_month=month,
        years=range(2020, 2031)
    )


@budgets_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    """创建预算"""
    categories = Category.query.filter_by(user_id=current_user.id, type='expense').all()
    
    form = BudgetForm(categories=categories)
    
    if form.validate_on_submit():
        # 检查是否已存在
        existing = Budget.query.filter_by(
            user_id=current_user.id,
            category_id=form.category_id.data if form.category_id.data else None,
            year=form.year.data,
            month=form.month.data if form.period.data == 'monthly' else None,
            period=form.period.data
        ).first()
        
        if existing:
            flash('该预算已存在，请编辑现有预算', 'warning')
            return redirect(url_for('budgets.edit', id=existing.id))
        
        budget = Budget(
            user_id=current_user.id,
            category_id=form.category_id.data if form.category_id.data else None,
            amount=form.amount.data,
            period=form.period.data,
            year=form.year.data,
            month=form.month.data if form.period.data == 'monthly' else None
        )
        db.session.add(budget)
        db.session.commit()
        
        flash('预算已创建', 'success')
        return redirect(url_for('budgets.index'))
    
    # 设置默认值
    now = datetime.utcnow()
    form.year.data = now.year
    form.month.data = now.month
    
    return render_template('budgets/form.html', form=form, title='新建预算')


@budgets_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """编辑预算"""
    budget = Budget.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    categories = Category.query.filter_by(user_id=current_user.id, type='expense').all()
    form = BudgetForm(obj=budget, categories=categories)
    
    if form.validate_on_submit():
        budget.category_id = form.category_id.data if form.category_id.data else None
        budget.amount = form.amount.data
        budget.period = form.period.data
        budget.year = form.year.data
        budget.month = form.month.data if form.period.data == 'monthly' else None
        db.session.commit()
        
        flash('预算已更新', 'success')
        return redirect(url_for('budgets.index'))
    
    return render_template('budgets/form.html', form=form, budget=budget, title='编辑预算')


@budgets_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """删除预算"""
    budget = Budget.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(budget)
    db.session.commit()
    
    flash('预算已删除', 'success')
    return redirect(url_for('budgets.index'))


@budgets_bp.route('/overview')
@login_required
def overview():
    """预算概览"""
    now = datetime.utcnow()
    current_year = now.year
    current_month = now.month
    
    # 获取所有月度预算及其执行情况
    budgets = Budget.query.filter_by(
        user_id=current_user.id,
        year=current_year,
        month=current_month,
        period='monthly'
    ).all()
    
    return render_template(
        'budgets/overview.html',
        budgets=budgets,
        current_year=current_year,
        current_month=current_month
    )
