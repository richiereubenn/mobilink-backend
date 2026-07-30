"""
main/forms/auth_forms.py
Forms untuk autentikasi manual: Register dan Login.
"""

from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from main.models import User


class RegisterForm(forms.Form):
    """Form registrasi customer baru (role RENTER)."""

    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'id': 'id_email',
            'placeholder': 'email@example.com',
            'autocomplete': 'email',
        }),
    )
    username = forms.CharField(
        label='Username',
        max_length=150,
        widget=forms.TextInput(attrs={
            'id': 'id_username',
            'placeholder': 'username',
            'autocomplete': 'username',
        }),
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'id': 'id_password1',
            'placeholder': '••••••••',
            'autocomplete': 'new-password',
        }),
    )
    password2 = forms.CharField(
        label='Konfirmasi Password',
        widget=forms.PasswordInput(attrs={
            'id': 'id_password2',
            'placeholder': '••••••••',
            'autocomplete': 'new-password',
        }),
    )

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Email ini sudah terdaftar.')
        return email

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Username ini sudah digunakan.')
        return username

    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if password:
            validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Password tidak cocok.')
        return cleaned_data

    def save(self):
        """Buat User baru dengan role RENTER."""
        user = User.objects.create_user(
            email=self.cleaned_data['email'],
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password1'],
            role=User.Role.RENTER,
        )
        return user


class LoginForm(forms.Form):
    """Form login dengan email atau username dan password."""

    email = forms.CharField(
        label='Email atau Username',
        widget=forms.TextInput(attrs={
            'id': 'id_login_email',
            'placeholder': 'Email atau Username',
            'autocomplete': 'username',
        }),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'id': 'id_login_password',
            'placeholder': '••••••••',
            'autocomplete': 'current-password',
        }),
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        if args and hasattr(args[0], 'method'):
            self.request = args[0]
            args = args[1:]
        self._user_cache = None
        super().__init__(*args, **kwargs)


    def clean(self):
        cleaned_data = super().clean()
        login_input = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if login_input and password:
            val = login_input.strip()
            # 1. Coba authenticate sebagai Email
            user = authenticate(
                self.request,
                username=val.lower(),
                password=password,
            )
            # 2. Jika gagal, coba cari User berdasarkan Username
            if user is None:
                try:
                    user_obj = User.objects.get(username__iexact=val)
                    user = authenticate(
                        self.request,
                        username=user_obj.email,
                        password=password,
                    )
                except User.DoesNotExist:
                    user = None

            self._user_cache = user
            if self._user_cache is None:
                raise forms.ValidationError('Email/Username atau password salah.')
            if not self._user_cache.is_active:
                raise forms.ValidationError('Akun ini dinonaktifkan.')

        return cleaned_data

    def get_user(self):
        return self._user_cache

