"""
交易记录表单
"""
from flask_wtf import FlaskForm
from wtforms import DecimalField, StringField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional, Length
from datetime import date


class TransactionForm(FlaskForm):
    """交易记录表单"""
    type = SelectField('类型', choices=[('expense', '支出'), ('income', '收入')], validators=[DataRequired()])
    amount = DecimalField('金额', validators=[
        DataRequired(message='请输入金额'),
        NumberRange(min=0.01, message='金额必须大于 0')
    ], places=2)
    category_id = SelectField('分类', coerce=int, validators=[DataRequired(message='请选择分类')])
    date = DateField('日期', validators=[DataRequired(message='请选择日期')], default=date.today)
    description = StringField('备注', validators=[Optional(), Length(max=500, message='备注最多 500 个字符')])
    submit = SubmitField('保存')
    
    def __init__(self, *args, categories=None, **kwargs):
        super().__init__(*args, **kwargs)
        if categories:
            self.category_id.choices = [(c.id, c.name) for c in categories]
