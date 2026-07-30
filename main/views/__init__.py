"""
main/views/__init__.py
"""
from .auth_views import RegisterView, LoginView, LogoutView, admin_required, AdminRequiredMixin
from .admin_views import (
    AdminCarListView,
    AdminCarCreateView,
    AdminCarUpdateView,
    AdminCarDeleteView,
)

__all__ = [
    'RegisterView',
    'LoginView',
    'LogoutView',
    'admin_required',
    'AdminRequiredMixin',
    'AdminCarListView',
    'AdminCarCreateView',
    'AdminCarUpdateView',
    'AdminCarDeleteView',
]
