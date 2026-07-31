"""
main/views/__init__.py
"""
from .auth_views import RegisterView, LoginView, LogoutView, CustomerProfileView, admin_required, AdminRequiredMixin
from .admin_views import (
    AdminCarListView,
    AdminCarCreateView,
    AdminCarUpdateView,
    AdminCarDeleteView,
)
from .car_views import CarListView, CarDetailView

__all__ = [
    'RegisterView',
    'LoginView',
    'LogoutView',
    'CustomerProfileView',
    'admin_required',
    'AdminRequiredMixin',
    'AdminCarListView',
    'AdminCarCreateView',
    'AdminCarUpdateView',
    'AdminCarDeleteView',
    'CarListView',
    'CarDetailView',
]
