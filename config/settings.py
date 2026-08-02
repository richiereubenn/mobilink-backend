"""
Django settings for Mobilink project.
"""

from pathlib import Path
from decouple import config

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# ─── Security ────────────────────────────────────────────────────────────────

SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')


# ─── Application Definition ──────────────────────────────────────────────────

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Django allauth (required)
    'django.contrib.sites',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    # Local apps
    'main',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # Logging: inject Trace ID unik ke setiap request (harus di posisi awal)
    'main.logging.middleware.TraceIDMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # allauth middleware
    'allauth.account.middleware.AccountMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],   # Root-level templates dir
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# ─── Database ────────────────────────────────────────────────────────────────

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='mobilink_db'),
        'USER': config('DB_USER', default='postgres'),
        'PASSWORD': config('DB_PASSWORD', default=''),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}


# ─── Custom User Model ───────────────────────────────────────────────────────

AUTH_USER_MODEL = 'main.User'


# ─── Password Validation ─────────────────────────────────────────────────────

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ─── Internationalization ────────────────────────────────────────────────────

LANGUAGE_CODE = 'id'
TIME_ZONE = 'Asia/Jakarta'
USE_I18N = True
USE_TZ = True


# ─── Static & Media Files ────────────────────────────────────────────────────

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# ─── Default Primary Key ─────────────────────────────────────────────────────

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ─── Django Allauth Config ───────────────────────────────────────────────────

SITE_ID = 1

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

ACCOUNT_LOGIN_METHODS = {'email'}
ACCOUNT_SIGNUP_FIELDS = ['email*', 'username*', 'password1*', 'password2*']
ACCOUNT_EMAIL_VERIFICATION = 'none'   # set 'mandatory' in production

SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'AUTH_PARAMS': {'access_type': 'online'},
    }
}
SOCIALACCOUNT_LOGIN_ON_GET = True

LOGIN_URL = '/auth/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/auth/login/'


# ─── Midtrans Payment ────────────────────────────────────────────────────────

MIDTRANS_SERVER_KEY = config('MIDTRANS_SERVER_KEY', default='')
MIDTRANS_CLIENT_KEY = config('MIDTRANS_CLIENT_KEY', default='')
MIDTRANS_IS_PRODUCTION = config('MIDTRANS_IS_PRODUCTION', default=False, cast=bool)


# ─── Logging ─────────────────────────────────────────────────────────────────
# Format berbeda per environment:
#   - Development (DEBUG=True)  → verbose human-readable ke console
#   - Production  (DEBUG=False) → JSON satu baris ke stdout (stdout di-collect
#     oleh Docker / cloud logging agent)

_LOG_LEVEL = 'DEBUG' if DEBUG else 'INFO'

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,   # jaga logger bawaan Django tetap aktif

    # ── Formatters ───────────────────────────────────────────────────────────
    'formatters': {
        # Human-readable — untuk development / local debugging
        'verbose': {
            'format': (
                '[{asctime}] [{levelname:<8}] '
                '[{trace_id}] '
                '[user:{user_id}/{user_role}] '
                '[{name}:{lineno}] '
                '{message}'
            ),
            'style': '{',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
        # JSON satu baris — untuk production (Docker, CloudWatch, Datadog)
        'json': {
            '()': 'main.logging.formatters.MobilinkJsonFormatter',
        },
    },

    # ── Filters ──────────────────────────────────────────────────────────────
    'filters': {
        # Selipkan trace_id + pastikan semua field ada agar format string tidak error
        'request_filter': {
            '()': 'main.logging.filters.RequestFilter',
        },
    },

    # ── Handlers ─────────────────────────────────────────────────────────────
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            # Dev → verbose, Production → JSON
            'formatter': 'verbose' if DEBUG else 'json',
            'filters': ['request_filter'],
        },
    },

    # ── Loggers ──────────────────────────────────────────────────────────────
    'loggers': {
        # Root logger — menangkap semua log dari aplikasi Mobilink
        '': {
            'handlers': ['console'],
            'level': _LOG_LEVEL,
            'propagate': True,
        },
        # Logger Django request — tangkap 4xx & 5xx HTTP errors
        'django.request': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
        # Logger DB query — aktifkan DEBUG hanya saat perlu analisa slow query
        'django.db.backends': {
            'handlers': ['console'],
            'level': 'WARNING',   # ganti ke 'DEBUG' untuk inspect semua SQL
            'propagate': False,
        },
        # Logger allauth — tangkap event login Google OAuth
        'allauth': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
