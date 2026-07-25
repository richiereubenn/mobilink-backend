"""
main/urls.py — App-level URL routing for Mobilink
Routes akan diisi per-fase implementasi.
"""

from django.urls import path

app_name = 'main'

urlpatterns = [
    # F6: Car Catalog (Public)
    # path('', views.LandingPageView.as_view(), name='landing'),
    # path('cars/', views.CarListView.as_view(), name='car_list'),
    # path('cars/<int:pk>/', views.CarDetailView.as_view(), name='car_detail'),

    # F3: Authentication
    # path('auth/login/', views.LoginView.as_view(), name='login'),
    # path('auth/register/', views.RegisterView.as_view(), name='register'),
    # path('auth/logout/', views.LogoutView.as_view(), name='logout'),

    # F5: Profile
    # path('profile/', views.CustomerProfileView.as_view(), name='profile'),

    # F7: Booking & Payment
    # path('rents/create/<int:car_id>/', views.CreateBookingView.as_view(), name='create_booking'),
    # path('rents/payment/<int:booking_id>/', views.PaymentCheckoutView.as_view(), name='payment_checkout'),
    # path('rents/history/', views.CustomerRentHistoryView.as_view(), name='rent_history'),
    # path('rents/<int:booking_id>/cancel/', views.CancelBookingView.as_view(), name='cancel_booking'),
    # path('payments/midtrans-webhook/', views.MidtransWebhookView.as_view(), name='midtrans_webhook'),

    # F4 + F8: Admin Dashboard
    # path('admin-dashboard/', views.AdminDashboardView.as_view(), name='admin_dashboard'),
    # path('admin-dashboard/cars/', views.AdminCarListView.as_view(), name='admin_car_list'),
]
