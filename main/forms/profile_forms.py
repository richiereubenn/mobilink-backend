"""
main/forms/profile_forms.py
Forms untuk Customer: Edit profil diri dan upload dokumen verifikasi (KTP + SIM).
"""

from django import forms
from main.models import CustomerProfile


class ProfileForm(forms.ModelForm):
    """
    Form edit data diri customer.
    Field: full_name, phone_number, address.
    """

    class Meta:
        model = CustomerProfile
        fields = ['full_name', 'phone_number', 'nik', 'sim_number', 'address']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'id': 'id_full_name',
                'placeholder': 'Nama Lengkap Sesuai KTP',
                'autocomplete': 'name',
                'class': 'form-input',
            }),
            'phone_number': forms.TextInput(attrs={
                'id': 'id_phone_number',
                'placeholder': '08xxxxxxxxxx',
                'autocomplete': 'tel',
                'class': 'form-input',
            }),
            'nik': forms.TextInput(attrs={
                'id': 'id_nik',
                'placeholder': '16 digit NIK',
                'maxlength': '20',
                'class': 'form-input',
            }),
            'sim_number': forms.TextInput(attrs={
                'id': 'id_sim_number',
                'placeholder': 'Nomor SIM A',
                'class': 'form-input',
            }),
            'address': forms.Textarea(attrs={
                'id': 'id_address',
                'rows': 3,
                'placeholder': 'Alamat lengkap sesuai KTP',
                'autocomplete': 'street-address',
                'class': 'form-textarea',
            }),
        }

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number', '').strip()
        if phone and not phone.replace('+', '').isdigit():
            raise forms.ValidationError('Nomor telepon hanya boleh berisi angka.')
        return phone

    def clean_nik(self):
        nik = self.cleaned_data.get('nik', '').strip()
        if nik and len(nik) != 16:
            raise forms.ValidationError('NIK harus 16 digit.')
        if nik and not nik.isdigit():
            raise forms.ValidationError('NIK hanya boleh berisi angka.')
        return nik


class DocumentUploadForm(forms.ModelForm):
    """
    Form upload foto KTP dan SIM A untuk verifikasi.
    Dipisah dari ProfileForm agar POST ke action yang sama tapi bisa diidentifikasi
    via hidden input 'form_type'.
    """

    class Meta:
        model = CustomerProfile
        fields = ['ktp_image', 'sim_image']
        widgets = {
            'ktp_image': forms.ClearableFileInput(attrs={
                'id': 'id_ktp_image',
                'class': 'form-file',
                'accept': 'image/*',
            }),
            'sim_image': forms.ClearableFileInput(attrs={
                'id': 'id_sim_image',
                'class': 'form-file',
                'accept': 'image/*',
            }),
        }
