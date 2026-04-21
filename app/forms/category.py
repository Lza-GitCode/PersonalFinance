"""
分类表单
"""
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField, SelectMultipleField
from wtforms.validators import DataRequired, Length


class CategoryForm(FlaskForm):
    """分类表单"""
    name = StringField('分类名称', validators=[
        DataRequired(message='请输入分类名称'),
        Length(max=50, message='分类名称最多 50 个字符')
    ])
    type = SelectField('类型', choices=[('expense', '支出'), ('income', '收入')], validators=[DataRequired()])
    icon = SelectField('图标', choices=[], default='fa-folder')
    color = StringField('颜色', default='#6c757d')
    submit = SubmitField('保存')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 设置图标选项
        self.icon.choices = [
            ('fa-utensils', '餐饮'),
            ('fa-shopping-cart', '购物'),
            ('fa-car', '交通'),
            ('fa-film', '娱乐'),
            ('fa-home', '居住'),
            ('fa-heartbeat', '医疗'),
            ('fa-graduation-cap', '教育'),
            ('fa-phone', '通讯'),
            ('fa-receipt', '其他支出'),
            ('fa-money-bill-wave', '工资'),
            ('fa-gift', '奖金'),
            ('fa-chart-line', '投资收益'),
            ('fa-briefcase', '兼职收入'),
            ('fa-wallet', '其他收入'),
            ('fa-folder', '默认'),
        ]
