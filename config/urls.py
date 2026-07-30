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

    # App routes (higher priority)
    path('', include('main.urls')),

    # Allauth routes (Google OAuth2)
    path('accounts/', include('allauth.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

