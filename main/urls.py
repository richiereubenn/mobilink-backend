"""
main/urls.py — App-level URL routing for Mobilink
"""

from django.urls import path
from main.views.auth_views import HomeView, LoginView, LogoutView, RegisterView, CustomerProfileView
from main.views.admin_views import (
    AdminCarListView,
    AdminCarCreateView,
    AdminCarUpdateView,
    AdminCarDeleteView,
)

app_name = 'main'

urlpatterns = [
    # ── Beranda (Landing Page) ────────────────────────────────────────────────
    path('', HomeView.as_view(), name='landing'),

    # ── F3: Authentication ────────────────────────────────────────────────────
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),

    # ── F6: Car Catalog (Public) — aktifkan saat F6 selesai ──────────────────
    # path('', views.LandingPageView.as_view(), name='landing'),
    # path('cars/', views.CarListView.as_view(), name='car_list'),
    # path('cars/<int:pk>/', views.CarDetailView.as_view(), name='car_detail'),

    # ── F5: Profile ───────────────────────────────────────────────────────────
    path('profile/', CustomerProfileView.as_view(), name='profile'),

    # ── F7: Booking & Payment — aktifkan saat F7 selesai ─────────────────────
    # path('rents/create/<int:car_id>/', views.CreateBookingView.as_view(), name='create_booking'),
    # path('rents/payment/<int:booking_id>/', views.PaymentCheckoutView.as_view(), name='payment_checkout'),
    # path('rents/history/', views.CustomerRentHistoryView.as_view(), name='rent_history'),
    # path('rents/<int:booking_id>/cancel/', views.CancelBookingView.as_view(), name='cancel_booking'),
    # path('payments/midtrans-webhook/', views.MidtransWebhookView.as_view(), name='midtrans_webhook'),

    # ── F4: Car Management (Admin) ───────────────────────────────────────────
    path('admin-dashboard/cars/', AdminCarListView.as_view(), name='admin_car_list'),
    path('admin-dashboard/cars/add/', AdminCarCreateView.as_view(), name='admin_car_create'),
    path('admin-dashboard/cars/<int:pk>/edit/', AdminCarUpdateView.as_view(), name='admin_car_edit'),
    path('admin-dashboard/cars/<int:pk>/delete/', AdminCarDeleteView.as_view(), name='admin_car_delete'),

    # ── F8: Admin Dashboard — aktifkan saat F8 selesai ───────────────────────
    # path('admin-dashboard/', views.AdminDashboardView.as_view(), name='admin_dashboard'),
    # path('admin-dashboard/rents/', views.AdminRentHistoryView.as_view(), name='admin_rent_history'),
    # path('admin-dashboard/renters/', views.AdminRenterListView.as_view(), name='admin_renter_list'),
    # path('admin-dashboard/rents/<int:booking_id>/cancel/', views.AdminCancelRentView.as_view(), name='admin_cancel_rent'),
]
