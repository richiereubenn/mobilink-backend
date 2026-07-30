"""
main/views/auth_views.py
Views untuk autentikasi: Register, Login, Logout.
Google OAuth2 ditangani otomatis oleh django-allauth di /auth/google/login/.
"""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View

from main.forms.auth_forms import LoginForm, RegisterForm


class RegisterView(View):
    """
    GET  /auth/register/ — Tampilkan form registrasi
    POST /auth/register/ — Proses registrasi user baru (role RENTER)
    """
    template_name = 'account/register.html'

    def get(self, request):
        # Redirect user yang sudah login
        if request.user.is_authenticated:
            return redirect('/')
        return render(request, self.template_name, {'form': RegisterForm()})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'Selamat datang, {user.username}! Akun berhasil dibuat.')
            return redirect('/')
        return render(request, self.template_name, {'form': form})


class LoginView(View):
    """
    GET  /auth/login/ — Tampilkan form login
    POST /auth/login/ — Proses login dengan email & password
    """
    template_name = 'account/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('/')
        return render(request, self.template_name, {'form': LoginForm()})

    def post(self, request):
        form = LoginForm(request.POST, request=request)
        if form.is_valid():

            user = form.get_user()
            login(request, user)
            messages.success(request, f'Selamat datang kembali, {user.username}!')
            # Safe redirect: tolak URL eksternal (open redirect prevention)
            next_url = request.GET.get('next', '/')
            if not url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                next_url = '/'
            return redirect(next_url)
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """POST /auth/logout/ — Logout user dan redirect ke halaman login."""

    def post(self, request):
        logout(request)
        messages.info(request, 'Kamu telah berhasil keluar.')
        return redirect('/auth/login/')


class HomeView(View):
    """GET / — Beranda sementara untuk testing sesi login/register."""

    def get(self, request):
        return render(request, 'home.html')



# ── Decorators / Guards ───────────────────────────────────────────────────────

def admin_required(view_func):
    """
    Decorator untuk view yang hanya boleh diakses oleh Admin (role=ADMIN).
    Redirect ke / jika user bukan admin.
    Usage: @admin_required
    """
    @login_required
    def wrapped(request, *args, **kwargs):
        if not request.user.is_admin:
            messages.error(request, 'Akses ditolak. Halaman ini khusus untuk Admin.')
            return redirect('/')
        return view_func(request, *args, **kwargs)
    return wrapped


class AdminRequiredMixin:
    """
    Mixin untuk class-based views yang hanya boleh diakses Admin.
    Usage: class MyView(AdminRequiredMixin, View): ...
    """
    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_admin:
            messages.error(request, 'Akses ditolak. Halaman ini khusus untuk Admin.')
            return redirect('/')
        return super().dispatch(request, *args, **kwargs)
