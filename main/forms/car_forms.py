"""
main/forms/car_forms.py
Form untuk Admin: Tambah dan Edit data mobil (Car CRUD).
"""

from django import forms
from main.models import Car


class CarForm(forms.ModelForm):
    """
    Form tambah/edit mobil untuk Admin.
    Semua field Car kecuali is_active (soft-delete dihandle terpisah via view).
    """

    class Meta:
        model = Car
        fields = [
            'brand',
            'name',
            'license_plate',
            'year',
            'transmission',
            'fuel_type',
            'capacity',
            'description',
            'main_image',
            'price_per_24h',
            'driver_fee_per_24h',
            'status',
        ]
        widgets = {
            'brand': forms.TextInput(attrs={
                'id': 'id_brand',
                'placeholder': 'Toyota, Honda, Suzuki...',
                'class': 'form-input',
            }),
            'name': forms.TextInput(attrs={
                'id': 'id_name',
                'placeholder': 'Avanza, Civic, Ertiga...',
                'class': 'form-input',
            }),
            'license_plate': forms.TextInput(attrs={
                'id': 'id_license_plate',
                'placeholder': 'B 1234 ABC',
                'class': 'form-input',
            }),
            'year': forms.NumberInput(attrs={
                'id': 'id_year',
                'placeholder': '2022',
                'min': '2000',
                'max': '2030',
                'class': 'form-input',
            }),
            'transmission': forms.Select(attrs={
                'id': 'id_transmission',
                'class': 'form-select',
            }),
            'fuel_type': forms.Select(attrs={
                'id': 'id_fuel_type',
                'class': 'form-select',
            }),
            'capacity': forms.NumberInput(attrs={
                'id': 'id_capacity',
                'placeholder': '4',
                'min': '1',
                'max': '20',
                'class': 'form-input',
            }),
            'description': forms.Textarea(attrs={
                'id': 'id_description',
                'rows': 3,
                'placeholder': 'Deskripsi singkat tentang kendaraan ini...',
                'class': 'form-textarea',
            }),
            'main_image': forms.ClearableFileInput(attrs={
                'id': 'id_main_image',
                'class': 'form-file',
                'accept': 'image/*',
            }),
            'price_per_24h': forms.NumberInput(attrs={
                'id': 'id_price_per_24h',
                'placeholder': '350000',
                'min': '0',
                'step': '1000',
                'class': 'form-input',
            }),
            'driver_fee_per_24h': forms.NumberInput(attrs={
                'id': 'id_driver_fee_per_24h',
                'placeholder': '0',
                'min': '0',
                'step': '1000',
                'class': 'form-input',
            }),
            'status': forms.Select(attrs={
                'id': 'id_status',
                'class': 'form-select',
            }),
        }

    def clean_license_plate(self):
        plate = self.cleaned_data['license_plate'].upper().strip()
        # Cek duplikat, kecuali saat edit (instance sudah punya pk)
        qs = Car.objects.filter(license_plate=plate)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Nomor plat ini sudah terdaftar.')
        return plate
