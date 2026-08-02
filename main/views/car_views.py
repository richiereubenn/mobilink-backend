"""
main/views/car_views.py
Views untuk Public: Car Catalog & Detail (F6).
Halaman publik — tidak memerlukan login.
"""

import logging

from django.shortcuts import get_object_or_404, render
from django.views import View

from main.models import Car

logger = logging.getLogger(__name__)


class CarListView(View):
    """
    GET /cars/
    Katalog mobil publik dengan filter transmisi, bahan bakar, kapasitas, dan sort harga.
    Hanya menampilkan mobil aktif (is_active=True).
    """
    template_name = 'customer/car_list.html'

    def get(self, request):
        cars = Car.objects.filter(is_active=True)

        # ── Search by brand / name ────────────────────────────────────────────
        q = request.GET.get('q', '').strip()
        if q:
            cars = cars.filter(
                models_Q_brand_name(q)
            )

        # ── Filter: Transmisi ─────────────────────────────────────────────────
        transmission = request.GET.get('transmission', '')
        if transmission in dict(Car.Transmission.choices):
            cars = cars.filter(transmission=transmission)

        # ── Filter: Bahan Bakar ───────────────────────────────────────────────
        fuel_type = request.GET.get('fuel_type', '')
        if fuel_type in dict(Car.FuelType.choices):
            cars = cars.filter(fuel_type=fuel_type)

        # ── Filter: Kapasitas Minimum ─────────────────────────────────────────
        capacity_min = request.GET.get('capacity_min', '')
        if capacity_min.isdigit() and int(capacity_min) > 0:
            cars = cars.filter(capacity__gte=int(capacity_min))

        # ── Filter: Status (hanya tampilkan ACTIVE secara default) ────────────
        show_maintenance = request.GET.get('show_maintenance', '')
        if not show_maintenance:
            cars = cars.filter(status=Car.Status.ACTIVE)

        # ── Sort ──────────────────────────────────────────────────────────────
        sort = request.GET.get('sort', '')
        if sort == 'price_asc':
            cars = cars.order_by('price_per_24h')
        elif sort == 'price_desc':
            cars = cars.order_by('-price_per_24h')
        elif sort == 'newest':
            cars = cars.order_by('-created_at')
        else:
            cars = cars.order_by('brand', 'name')

        total = cars.count()
        logger.debug(
            "Katalog mobil diakses — total=%s q=%r transmission=%r fuel=%r sort=%r user_id=%s",
            total, q, transmission, fuel_type, sort,
            request.user.id if request.user.is_authenticated else 'anonymous',
        )
        return render(request, self.template_name, {
            'cars': cars,
            'total_count': total,
            # Preserve filter state in template
            'current_q': q,
            'current_transmission': transmission,
            'current_fuel_type': fuel_type,
            'current_capacity_min': capacity_min,
            'current_sort': sort,
            # Choices for filter dropdowns
            'transmission_choices': Car.Transmission.choices,
            'fuel_type_choices': Car.FuelType.choices,
        })


class CarDetailView(View):
    """
    GET /cars/<int:pk>/
    Halaman detail mobil publik.
    Hanya mobil aktif (is_active=True) yang dapat diakses.
    """
    template_name = 'customer/car_detail.html'

    def get(self, request, pk):
        car = get_object_or_404(Car, pk=pk, is_active=True)
        logger.debug(
            "Detail mobil diakses — car_id=%s brand=%s name=%s user_id=%s",
            car.pk, car.brand, car.name,
            request.user.id if request.user.is_authenticated else 'anonymous',
        )
        return render(request, self.template_name, {'car': car})


# ── Helper ────────────────────────────────────────────────────────────────────

def models_Q_brand_name(q):
    """Helper: membuat Q object untuk search brand OR name (case-insensitive)."""
    from django.db.models import Q
    return Q(brand__icontains=q) | Q(name__icontains=q)
