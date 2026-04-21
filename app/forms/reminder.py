"""
账单提醒表单
"""
from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, SelectField, IntegerField, DateField, BooleanField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional, Length
from datetime import date


class ReminderForm(FlaskForm):
    """账单提醒表单"""
    name = StringField('账单名称', validators=[
        DataRequired(message='请输入账单名称'),
        Length(max=100, message='账单名称最多 100 个字符')
    ])
    amount = DecimalField('金额', validators=[
        DataRequired(message='请输入金额'),
        NumberRange(min=0.01, message='金额必须大于 0')
    ], places=2)
    category_id = SelectField('分类', coerce=int, validators=[DataRequired(message='请选择分类')])
    frequency = SelectField('频率', choices=[
        ('daily', '每天'),
        ('weekly', '每周'),
        ('monthly', '每月'),
        ('yearly', '每年'),
        ('once', '一次性')
    ], validators=[DataRequired()])
    day_of_month = IntegerField('每月日期', validators=[Optional(), NumberRange(min=1, max=31)])
    next_due_date = DateField('下次到期日', validators=[DataRequired()], default=date.today)
    notify_days_before = IntegerField('提前通知天数', default=3, validators=[NumberRange(min=0, max=30)])
    is_active = BooleanField('启用', default=True)
    submit = SubmitField('保存')
    
    def __init__(self, *args, categories=None, **kwargs):
        super().__init__(*args, **kwargs)
        if categories:
            self.category_id.choices = [(c.id, c.name) for c in categories]
