"""
main/models/__init__.py
Export semua model agar bisa diimport langsung dari `main.models`.

Usage:
    from main.models import User, Car, Booking, Payment, CustomerProfile
"""

from .user import User
from .customer_profile import CustomerProfile
from .car import Car
from .booking import Booking, generate_booking_code
from .payment import Payment

__all__ = [
    'User',
    'CustomerProfile',
    'Car',
    'Booking',
    'generate_booking_code',
    'Payment',
]
