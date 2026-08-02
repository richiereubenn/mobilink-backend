"""
main/views/auth_views.py
Views untuk autentikasi: Register, Login, Logout.
Google OAuth2 ditangani otomatis oleh django-allauth di /auth/google/login/.
F5: CustomerProfileView — edit profil & upload dokumen verifikasi.
"""

import logging

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View

from main.forms.auth_forms import LoginForm, RegisterForm
from main.forms.profile_forms import DocumentUploadForm, ProfileForm

logger = logging.getLogger(__name__)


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
            logger.info(
                "Registrasi berhasil — user_id=%s username=%s",
                user.id, user.username,
            )
            messages.success(request, f'Selamat datang, {user.username}! Akun berhasil dibuat.')
            return redirect('/')
        logger.warning(
            "Registrasi gagal — email=%s errors=%s",
            request.POST.get('email', '-'), form.errors.as_json(),
        )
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
            logger.info(
                "Login berhasil — user_id=%s username=%s ip=%s",
                user.id, user.username, request.META.get('REMOTE_ADDR', '-'),
            )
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
        logger.warning(
            "Login gagal — email=%s ip=%s",
            request.POST.get('login', '-'), request.META.get('REMOTE_ADDR', '-'),
        )
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """POST /auth/logout/ — Logout user dan redirect ke halaman login."""

    def post(self, request):
        user_id = request.user.id
        username = request.user.username
        logout(request)
        logger.info("Logout berhasil — user_id=%s username=%s", user_id, username)
        messages.info(request, 'Kamu telah berhasil keluar.')
        return redirect('/auth/login/')


class HomeView(View):
    """GET / — Beranda: Hero section + featured cars."""

    def get(self, request):
        from main.models import Car
        featured_cars = Car.objects.filter(
            is_active=True, status=Car.Status.ACTIVE
        ).order_by('-created_at')[:4]
        return render(request, 'home.html', {'featured_cars': featured_cars})



class CustomerProfileView(View):
    """
    GET  /profile/ — Tampilkan halaman profil customer (data diri + status dokumen)
    POST /profile/ — Proses update profil ATAU upload dokumen, tergantung 'form_type' hidden field
    """
    template_name = 'account/profile.html'

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def _get_profile(self, request):
        """Ambil atau buat CustomerProfile untuk user yang sedang login."""
        from main.models import CustomerProfile
        profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
        return profile

    def get(self, request):
        profile = self._get_profile(request)
        return render(request, self.template_name, {
            'profile_form': ProfileForm(instance=profile),
            'doc_form': DocumentUploadForm(instance=profile),
            'profile': profile,
        })

    def post(self, request):
        profile = self._get_profile(request)
        form_type = request.POST.get('form_type')

        if form_type == 'document':
            # ── Upload dokumen KTP / SIM ──────────────────────────────────────
            doc_form = DocumentUploadForm(request.POST, request.FILES, instance=profile)
            if doc_form.is_valid():
                doc_form.save()
                logger.info(
                    "Upload dokumen berhasil — user_id=%s",
                    request.user.id,
                )
                messages.success(request, 'Dokumen berhasil diupload.')
                return redirect('main:profile')
            logger.warning(
                "Upload dokumen gagal — user_id=%s errors=%s",
                request.user.id, doc_form.errors.as_json(),
            )
            # Jaga profile_form tetap bound dengan data existing
            profile_form = ProfileForm(instance=profile)
            return render(request, self.template_name, {
                'profile_form': profile_form,
                'doc_form': doc_form,
                'profile': profile,
            })

        else:
            # ── Edit data diri (default) ──────────────────────────────────────
            profile_form = ProfileForm(request.POST, instance=profile)
            if profile_form.is_valid():
                profile_form.save()
                logger.info(
                    "Profil diperbarui — user_id=%s",
                    request.user.id,
                )
                messages.success(request, 'Profil berhasil diperbarui.')
                return redirect('main:profile')
            logger.warning(
                "Update profil gagal — user_id=%s errors=%s",
                request.user.id, profile_form.errors.as_json(),
            )
            doc_form = DocumentUploadForm(instance=profile)
            return render(request, self.template_name, {
                'profile_form': profile_form,
                'doc_form': doc_form,
                'profile': profile,
            })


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
