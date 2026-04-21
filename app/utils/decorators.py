"""
装饰器工具
"""
from functools import wraps
from flask import abort
from flask_login import current_user


def admin_required(f):
    """管理员权限装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 这里可以添加管理员检查逻辑
        # 目前简单实现，后续可扩展
        if not current_user.is_authenticated:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function
