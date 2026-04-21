"""
认证相关表单
"""
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, Optional, Regexp
from app.models.user import User


class LoginForm(FlaskForm):
    """登录表单 - 支持用户名/邮箱/手机号登录"""
    login_id = StringField('用户名/邮箱/手机号', validators=[DataRequired(message='请输入用户名、邮箱或手机号')])
    password = PasswordField('密码', validators=[DataRequired(message='请输入密码')])
    remember_me = BooleanField('记住我')
    submit = SubmitField('登录')


class PhoneLoginForm(FlaskForm):
    """手机号验证码登录表单"""
    phone = StringField('手机号', validators=[
        DataRequired(message='请输入手机号'),
        Regexp(r'^1[3-9]\d{9}$', message='请输入有效的 11 位手机号码')
    ])
    sms_code = StringField('验证码', validators=[
        DataRequired(message='请输入验证码'),
        Length(6, 6, message='验证码为 6 位数字')
    ])
    remember_me = BooleanField('记住我')
    submit = SubmitField('登录')


class RegistrationForm(FlaskForm):
    """注册表单"""
    username = StringField('用户名', validators=[
        DataRequired(message='请输入用户名'),
        Length(min=3, max=50, message='用户名长度必须在 3-50 个字符之间')
    ])
    email = StringField('邮箱', validators=[
        DataRequired(message='请输入邮箱'),
        Email(message='请输入有效的邮箱地址')
    ])
    phone = StringField('手机号', validators=[
        Optional(),
        Regexp(r'^1[3-9]\d{9}$', message='请输入有效的 11 位手机号码')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(message='请输入密码'),
        Length(min=6, max=128, message='密码长度必须在 6-128 个字符之间')
    ])
    confirm_password = PasswordField('确认密码', validators=[
        DataRequired(message='请确认密码'),
        EqualTo('password', message='两次输入的密码不一致')
    ])
    submit = SubmitField('注册')
    
    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('该用户名已被注册')
    
    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('该邮箱已被注册')
    
    def validate_phone(self, field):
        if field.data and User.query.filter_by(phone=field.data).first():
            raise ValidationError('该手机号已被注册')


class ProfileForm(FlaskForm):
    """个人资料表单"""
    email = StringField('邮箱', validators=[
        DataRequired(message='请输入邮箱'),
        Email(message='请输入有效的邮箱地址')
    ])
    phone = StringField('手机号', validators=[
        Optional(),
        Regexp(r'^1[3-9]\d{9}$', message='请输入有效的 11 位手机号码')
    ])
    currency = StringField('货币', default='CNY')
    theme = StringField('主题', default='light')
    submit = SubmitField('保存')
    
    def __init__(self, user_id=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_id = user_id
    
    def validate_email(self, field):
        user = User.query.filter_by(email=field.data).first()
        if user and user.id != self.user_id:
            raise ValidationError('该邮箱已被使用')
    
    def validate_phone(self, field):
        if field.data:
            user = User.query.filter_by(phone=field.data).first()
            if user and user.id != self.user_id:
                raise ValidationError('该手机号已被使用')
