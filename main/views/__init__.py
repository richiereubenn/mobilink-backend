"""
main/views/__init__.py
"""
from .auth_views import RegisterView, LoginView, LogoutView, admin_required, AdminRequiredMixin

__all__ = [
    'RegisterView',
    'LoginView',
    'LogoutView',
    'admin_required',
    'AdminRequiredMixin',
]
