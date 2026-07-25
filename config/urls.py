"""
Root URL Configuration — Mobilink
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django admin portal
    path('admin/', admin.site.urls),

    # Allauth routes (Google OAuth2 + account management)
    # Override default /accounts/ prefix → /auth/
    path('auth/', include('allauth.urls')),

    # App routes
    path('', include('main.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
