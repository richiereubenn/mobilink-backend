"""
main/views/admin_views.py
Views untuk Admin: Car Management (F4) — List, Create, Update, Soft-Delete.
Semua view dilindungi AdminRequiredMixin.
"""

import logging

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from main.forms.car_forms import CarForm
from main.models import Car
from main.views.auth_views import AdminRequiredMixin

logger = logging.getLogger(__name__)


class AdminCarListView(AdminRequiredMixin, View):
    """
    GET /admin-dashboard/cars/
    Tabel semua mobil (aktif + non-aktif) dengan tombol aksi.
    """
    template_name = 'admin/car_list.html'

    def get(self, request):
        cars = Car.objects.all().order_by('brand', 'name')
        return render(request, self.template_name, {'cars': cars})


class AdminCarCreateView(AdminRequiredMixin, View):
    """
    GET  /admin-dashboard/cars/add/  → Tampilkan form tambah mobil
    POST /admin-dashboard/cars/add/  → Simpan mobil baru
    """
    template_name = 'admin/car_form.html'

    def get(self, request):
        form = CarForm()
        return render(request, self.template_name, {
            'form': form,
            'action': 'Tambah',
            'page_title': 'Tambah Mobil Baru',
        })

    def post(self, request):
        form = CarForm(request.POST, request.FILES)
        if form.is_valid():
            car = form.save()
            logger.info(
                "Mobil baru ditambahkan — car_id=%s brand=%s name=%s oleh admin_id=%s",
                car.pk, car.brand, car.name, request.user.id,
            )
            messages.success(request, f'Mobil {car} berhasil ditambahkan.')
            return redirect('main:admin_car_list')
        logger.warning(
            "Gagal tambah mobil — admin_id=%s errors=%s",
            request.user.id, form.errors.as_json(),
        )
        return render(request, self.template_name, {
            'form': form,
            'action': 'Tambah',
            'page_title': 'Tambah Mobil Baru',
        })


class AdminCarUpdateView(AdminRequiredMixin, View):
    """
    GET  /admin-dashboard/cars/<pk>/edit/  → Tampilkan form edit mobil
    POST /admin-dashboard/cars/<pk>/edit/  → Simpan perubahan data mobil
    """
    template_name = 'admin/car_form.html'

    def get(self, request, pk):
        car = get_object_or_404(Car, pk=pk)
        form = CarForm(instance=car)
        return render(request, self.template_name, {
            'form': form,
            'car': car,
            'action': 'Edit',
            'page_title': f'Edit Mobil — {car}',
        })

    def post(self, request, pk):
        car = get_object_or_404(Car, pk=pk)
        form = CarForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            car = form.save()
            logger.info(
                "Mobil diperbarui — car_id=%s brand=%s name=%s oleh admin_id=%s",
                car.pk, car.brand, car.name, request.user.id,
            )
            messages.success(request, f'Mobil {car} berhasil diperbarui.')
            return redirect('main:admin_car_list')
        logger.warning(
            "Gagal update mobil — car_id=%s admin_id=%s errors=%s",
            pk, request.user.id, form.errors.as_json(),
        )
        return render(request, self.template_name, {
            'form': form,
            'car': car,
            'action': 'Edit',
            'page_title': f'Edit Mobil — {car}',
        })


class AdminCarDeleteView(AdminRequiredMixin, View):
    """
    POST /admin-dashboard/cars/<pk>/delete/
    Soft-delete: set is_active=False, tidak hapus dari DB.
    """

    def post(self, request, pk):
        car = get_object_or_404(Car, pk=pk)
        car.is_active = False
        car.save(update_fields=['is_active', 'updated_at'])
        logger.info(
            "Mobil di-nonaktifkan (soft-delete) — car_id=%s brand=%s name=%s oleh admin_id=%s",
            car.pk, car.brand, car.name, request.user.id,
        )
        messages.warning(request, f'Mobil {car} telah dinonaktifkan (soft-delete).')
        return redirect('main:admin_car_list')
