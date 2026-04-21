"""
表单模块
"""
from app.forms.auth import LoginForm, RegistrationForm, ProfileForm
from app.forms.transaction import TransactionForm
from app.forms.category import CategoryForm
from app.forms.budget import BudgetForm
from app.forms.reminder import ReminderForm

__all__ = [
    'LoginForm',
    'RegistrationForm',
    'ProfileForm',
    'TransactionForm',
    'CategoryForm',
    'BudgetForm',
    'ReminderForm'
]
