"""
预算表单
"""
from flask_wtf import FlaskForm
from wtforms import DecimalField, SelectField, IntegerField, SelectMultipleField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional


class BudgetForm(FlaskForm):
    """预算表单"""
    category_id = SelectField('分类', coerce=int, validators=[Optional()])
    amount = DecimalField('预算金额', validators=[
        DataRequired(message='请输入预算金额'),
        NumberRange(min=0.01, message='金额必须大于 0')
    ], places=2)
    period = SelectField('周期', choices=[('monthly', '月度'), ('yearly', '年度')], validators=[DataRequired()])
    year = IntegerField('年份', validators=[DataRequired(), NumberRange(min=2000, max=2100)])
    month = IntegerField('月份', validators=[Optional(), NumberRange(min=1, max=12)])
    submit = SubmitField('保存')
    
    def __init__(self, *args, categories=None, **kwargs):
        super().__init__(*args, **kwargs)
        if categories:
            # 添加"总预算"选项
            self.category_id.choices = [(0, '总预算')] + [(c.id, c.name) for c in categories if c.type == 'expense']
