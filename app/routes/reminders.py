"""
账单提醒路由模块
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.reminder import BillReminder
from app.models.category import Category
from app.forms.reminder import ReminderForm
from datetime import datetime, timedelta

reminders_bp = Blueprint('reminders', __name__, template_folder='../templates/reminders')


@reminders_bp.route('/')
@login_required
def index():
    """提醒列表"""
    # 获取所有提醒
    all_reminders = BillReminder.query.filter_by(
        user_id=current_user.id
    ).order_by(BillReminder.next_due_date.asc()).all()
    
    # 分类
    active_reminders = [r for r in all_reminders if r.is_active]
    inactive_reminders = [r for r in all_reminders if not r.is_active]
    
    # 到期和即将到期
    due_reminders = BillReminder.get_due_reminders(current_user.id)
    upcoming_reminders = BillReminder.get_upcoming_reminders(current_user.id)
    
    return render_template(
        'reminders/manage.html',
        active_reminders=active_reminders,
        inactive_reminders=inactive_reminders,
        due_reminders=due_reminders,
        upcoming_reminders=upcoming_reminders
    )


@reminders_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    """创建提醒"""
    categories = Category.query.filter_by(user_id=current_user.id).all()
    system_categories = Category.query.filter_by(user_id=None).all()
    all_categories = categories + system_categories
    
    form = ReminderForm(categories=all_categories)
    
    if form.validate_on_submit():
        reminder = BillReminder(
            user_id=current_user.id,
            name=form.name.data,
            amount=form.amount.data,
            category_id=form.category_id.data,
            frequency=form.frequency.data,
            day_of_month=form.day_of_month.data,
            next_due_date=form.next_due_date.data,
            notify_days_before=form.notify_days_before.data,
            is_active=form.is_active.data
        )
        db.session.add(reminder)
        db.session.commit()
        
        flash('账单提醒已创建', 'success')
        return redirect(url_for('reminders.index'))
    
    return render_template('reminders/form.html', form=form, title='新建提醒')


@reminders_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """编辑提醒"""
    reminder = BillReminder.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    categories = Category.query.filter_by(user_id=current_user.id).all()
    system_categories = Category.query.filter_by(user_id=None).all()
    all_categories = categories + system_categories
    
    form = ReminderForm(obj=reminder, categories=all_categories)
    
    if form.validate_on_submit():
        reminder.name = form.name.data
        reminder.amount = form.amount.data
        reminder.category_id = form.category_id.data
        reminder.frequency = form.frequency.data
        reminder.day_of_month = form.day_of_month.data
        reminder.next_due_date = form.next_due_date.data
        reminder.notify_days_before = form.notify_days_before.data
        reminder.is_active = form.is_active.data
        db.session.commit()
        
        flash('账单提醒已更新', 'success')
        return redirect(url_for('reminders.index'))
    
    return render_template('reminders/form.html', form=form, reminder=reminder, title='编辑提醒')


@reminders_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """删除提醒"""
    reminder = BillReminder.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(reminder)
    db.session.commit()
    
    flash('账单提醒已删除', 'success')
    return redirect(url_for('reminders.index'))


@reminders_bp.route('/<int:id>/mark-paid', methods=['POST'])
@login_required
def mark_paid(id):
    """标记为已支付"""
    reminder = BillReminder.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    reminder.mark_as_paid()
    
    flash(f'"{reminder.name}" 已标记为已支付', 'success')
    return redirect(url_for('reminders.index'))


@reminders_bp.route('/<int:id>/toggle', methods=['POST'])
@login_required
def toggle(id):
    """切换启用状态"""
    reminder = BillReminder.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    reminder.is_active = not reminder.is_active
    db.session.commit()
    
    status = '启用' if reminder.is_active else '禁用'
    flash(f'账单提醒已{status}', 'success')
    return redirect(url_for('reminders.index'))
