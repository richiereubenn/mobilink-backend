# System Architecture Specification
## Mobilink - Single-Owner Web Car Rental System

* **Document Version:** 1.0.0
* **Date:** 2026-07-24

---

## 1. Technology Stack & Pattern

* **Core Framework:** Django 5.x (Python)
* **Architecture Pattern:** Full-stack Django Monolith (MVT - Model View Template)
* **Frontend UI & Styling:** Django HTML Templates + Tailwind CSS + Vanilla JS / Alpine.js (UI Interactions)
* **Authentication Subsystem:** `django.contrib.auth` (Session-based Auth) + `django-allauth` (Google OAuth2). Strategy: allauth di-include di `/auth/` prefix (override default `/accounts/`). Manual login/register di `/auth/login/` & `/auth/register/` — Google OAuth2 allauth routes di `/auth/google/login/`. **Tidak konflik** karena path berbeda.
* **Database:** SQLite (Development) / PostgreSQL (Production)
* **Payment Subsystem:** Midtrans Snap JS SDK (Client-side) & Server-to-Server Webhook Notification Handler (Backend). **Sync flow:** Webhook → update `Payment.status` dulu → `booking_service.sync_booking_status()` update `Booking.status` berdasarkan Payment status.
* **Media & Storage:** Django Media Storage System (Upload Foto Armada & Dokumen KTP/SIM)

---

## 2. Project Directory Structure

```text
mobilink/
├── manage.py
├── requirements.txt
│
├── static/                         # Static Assets (Tailwind Output, JS)
│   ├── css/
│   │   └── output.css              # Compiled Tailwind CSS output
│   └── js/
│
├── templates/                      # Root-level HTML Templates (bukan di dalam app)
│   ├── base.html                   # Main Layout (Navbar, Footer, Tailwind base)
│   ├── components/                 # Reusable UI Components (card, modal, alert)
│   ├── customer/                   # Customer Pages (Catalog, Booking, History)
│   ├── admin/                      # Admin Dashboard & Car CRUD Pages
│   └── account/                    # Login, Register, Profile, KTP Upload
│
├── media/                          # Uploaded User & Car Assets (gitignored)
│   ├── cars/                       # Foto Armada Mobil
│   ├── documents/ktp/              # File Dokumen KTP Customer
│   └── documents/sim/              # File Dokumen SIM Customer
│
├── config/                         # Main Configuration App
│   ├── settings.py                 # Django settings (DB, Auth, Midtrans, Tailwind, DIRS)
│   ├── urls.py                     # Root URL Router
│   ├── wsgi.py
│   └── asgi.py
│
└── main/                           # Core Business Logic App
    ├── migrations/
    ├── models/                     # Data Models (split per domain, bukan 1 file)
    │   ├── __init__.py             # Export semua model: from .user import User, dst.
    │   ├── user.py                 # CustomUser Model
    │   ├── car.py                  # Car Model
    │   ├── booking.py              # Booking Model
    │   └── payment.py              # Payment Model
    ├── views/                      # View Handlers (split per domain)
    │   ├── __init__.py
    │   ├── auth_views.py           # Login, Register, Google OAuth
    │   ├── car_views.py            # Public Catalog & Detail Views
    │   ├── booking_views.py        # Booking & Checkout Views
    │   ├── admin_views.py          # Admin Dashboard & CRUD Views
    │   └── webhook_views.py        # Midtrans Webhook Receiver
    ├── forms/                      # Django Forms (split per domain, bukan 1 file)
    │   ├── __init__.py
    │   ├── auth_forms.py           # RegisterForm, LoginForm
    │   ├── car_forms.py            # CarForm (Admin CRUD)
    │   ├── booking_forms.py        # BookingForm (durasi, supir, checkout)
    │   └── profile_forms.py        # ProfileForm, DocumentUploadForm
    ├── services/                   # Business Services & Third-Party Integration
    │   ├── payment_service.py      # Midtrans Snap API & Signature Validation
    │   └── booking_service.py      # Pricing Calculator & Availability Engine
    ├── urls.py                     # App Level Routing
    └── admin.py                    # Django Admin Site Registration
```

### Kenapa Struktur Ini?

| Keputusan | Alasan |
|---|---|
| `models/` folder (bukan `models.py`) | 5 model dalam 1 file = sulit navigasi. Split per domain lebih maintainable. |
| `forms/` folder (bukan `forms.py`) | 4+ form dalam 1 file = bloated. Split per domain lebih mudah dicari. |
| `templates/` di root, bukan di `main/` | Standard Django multi-app. Daftarkan via `TEMPLATES[DIRS]` di `settings.py`. |
| `static/` di root | Tailwind CLI output (`output.css`) harus accessible via `STATICFILES_DIRS`. |

---

## 3. URL Routing & Page Map

### A. Public & Customer Routes
- `GET /` $\rightarrow$ Landing Page & Katalog Mobil Unggulan (`LandingPageView`)
- `GET /cars/` $\rightarrow$ Katalog Mobil Lengkap & Filter (`CarListView`)
- `GET /cars/<int:pk>/` $\rightarrow$ Detail Mobil & Form Booking (`CarDetailView`)
- `GET /auth/login/`, `POST /auth/login/` $\rightarrow$ Halaman Login (`LoginView`)
- `GET /auth/register/`, `POST /auth/register/` $\rightarrow$ Halaman Registrasi (`RegisterView`)
- `GET /profile/`, `POST /profile/` $\rightarrow$ Kelola Profil & Upload KTP/SIM (`CustomerProfileView`)
- `GET /rents/create/<int:car_id>/`, `POST /rents/create/<int:car_id>/` $\rightarrow$ Form Booking & Validasi Jadwal (`CreateBookingView`)
- `GET /rents/payment/<int:booking_id>/` $\rightarrow$ Halaman Bayar / Widget Midtrans (`PaymentCheckoutView`)
- `GET /rents/history/` $\rightarrow$ Riwayat Pemesanan Customer (`CustomerRentHistoryView`)
- `POST /rents/<int:booking_id>/cancel/` $\rightarrow$ Pembatalan Booking Customer (`CancelBookingView`)

### B. Owner / Admin Routes
- `GET /admin-dashboard/` $\rightarrow$ Dashboard Admin & Stat Ringkas (`AdminDashboardView`)
- `GET /admin-dashboard/cars/` $\rightarrow$ Kelola Tabel Mobil (`AdminCarListView`)
- `GET /admin-dashboard/cars/add/`, `POST /admin-dashboard/cars/add/` $\rightarrow$ Tambah Mobil Baru (`AdminCarCreateView`)
- `GET /admin-dashboard/cars/<int:pk>/edit/`, `POST /admin-dashboard/cars/<int:pk>/edit/` $\rightarrow$ Edit Mobil (`AdminCarUpdateView`)
- `POST /admin-dashboard/cars/<int:pk>/delete/` $\rightarrow$ Hapus / Soft-delete Mobil (`AdminCarDeleteView`)
- `GET /admin-dashboard/rents/` $\rightarrow$ Laporan Riwayat Pemesanan Semua Customer (`AdminRentHistoryView`)
- `GET /admin-dashboard/renters/` $\rightarrow$ Daftar Pelanggan (`AdminRenterListView`)
- `POST /admin-dashboard/rents/<int:booking_id>/cancel/` $\rightarrow$ Pembatalan oleh Admin (`AdminCancelRentView`)

### C. Webhook Route
- `POST /payments/midtrans-webhook/` $\rightarrow$ Server-to-Server Callback Notification (`MidtransWebhookView`)

---
