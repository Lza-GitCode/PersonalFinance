"""
分类管理路由模块
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.category import Category, SYSTEM_CATEGORIES
from app.forms.category import CategoryForm

categories_bp = Blueprint('categories', __name__, template_folder='../templates/categories')


@categories_bp.route('/')
@login_required
def index():
    """分类列表"""
    # 用户自定义分类
    user_categories = Category.query.filter_by(user_id=current_user.id).all()
    
    # 系统分类
    system_categories = Category.query.filter_by(user_id=None).all()
    
    return render_template(
        'categories/manage.html',
        user_categories=user_categories,
        system_categories=system_categories
    )


@categories_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    """创建分类"""
    form = CategoryForm()
    
    if form.validate_on_submit():
        category = Category(
            user_id=current_user.id,
            name=form.name.data,
            type=form.type.data,
            icon=form.icon.data,
            color=form.color.data
        )
        db.session.add(category)
        db.session.commit()
        
        flash('分类已创建', 'success')
        return redirect(url_for('categories.index'))
    
    return render_template('categories/form.html', form=form, title='新建分类')


@categories_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """编辑分类"""
    category = Category.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    if category.is_system:
        flash('系统分类不可编辑', 'warning')
        return redirect(url_for('categories.index'))
    
    form = CategoryForm(obj=category)
    
    if form.validate_on_submit():
        category.name = form.name.data
        category.type = form.type.data
        category.icon = form.icon.data
        category.color = form.color.data
        db.session.commit()
        
        flash('分类已更新', 'success')
        return redirect(url_for('categories.index'))
    
    return render_template('categories/form.html', form=form, category=category, title='编辑分类')


@categories_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """删除分类"""
    category = Category.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    if category.is_system:
        flash('系统分类不可删除', 'warning')
        return redirect(url_for('categories.index'))
    
    # 检查是否有交易使用该分类
    if category.transactions.count() > 0:
        flash('该分类下有交易记录，无法删除', 'warning')
        return redirect(url_for('categories.index'))
    
    db.session.delete(category)
    db.session.commit()
    
    flash('分类已删除', 'success')
    return redirect(url_for('categories.index'))


@categories_bp.route('/system')
@login_required
def system():
    """系统分类列表"""
    return render_template('categories/system.html', 
                         system_categories=SYSTEM_CATEGORIES)
