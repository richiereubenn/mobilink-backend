from django.contrib import admin
from main.models import User, CustomerProfile, Car, Booking, Payment


# ── User ──────────────────────────────────────────────────────────────────────

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'username', 'role', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('email', 'username')
    ordering = ('-date_joined',)


# ── CustomerProfile ───────────────────────────────────────────────────────────

@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'phone_number', 'nik', 'is_doc_complete')
    search_fields = ('user__email', 'full_name', 'nik')

    @admin.display(boolean=True, description='Docs Complete?')
    def is_doc_complete(self, obj):
        return obj.is_doc_complete


# ── Car ───────────────────────────────────────────────────────────────────────

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('brand', 'name', 'license_plate', 'transmission', 'status', 'is_active', 'price_per_24h')
    list_filter = ('status', 'is_active', 'transmission', 'fuel_type')
    search_fields = ('name', 'brand', 'license_plate')
    ordering = ('brand', 'name')


# ── Booking ───────────────────────────────────────────────────────────────────

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_code', 'renter', 'car', 'start_time', 'end_time', 'status', 'total_price')
    list_filter = ('status', 'with_driver')
    search_fields = ('booking_code', 'renter__email', 'car__license_plate')
    ordering = ('-created_at',)
    readonly_fields = ('booking_code', 'created_at', 'updated_at')


# ── Payment ───────────────────────────────────────────────────────────────────

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order_code', 'booking', 'status', 'paid_at', 'created_at')
    list_filter = ('status',)
    search_fields = ('order_code', 'booking__booking_code')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'raw_response')
