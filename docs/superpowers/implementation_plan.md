# Implementation Plan — Mobilink MVP v1.0
**Stack:** Django 5.x · SQLite→PostgreSQL · Tailwind CSS · Alpine.js · Midtrans Snap  
**Pattern:** Full-stack Monolith (MVT)  
**Date:** 2026-07-25  

---

## Urutan Eksekusi (Dependency Order)

```
FASE 1: Fondasi Proyek
  └─ F1: Project Setup & Config

FASE 2: Data Layer
  └─ F2: Models & Migrations

FASE 3: Auth System
  └─ F3: Authentication (Manual + Google OAuth2)

FASE 4: Core Business Features (bisa paralel setelah F2 done)
  ├─ F4: Car Management (Admin)
  ├─ F5: Customer Profile & Docs Upload
  └─ F6: Car Catalog & Detail (Public)

FASE 5: Booking & Payment (bergantung ke F4, F5, F6)
  └─ F7: Booking Engine + Midtrans Payment

FASE 6: Admin Dashboard (bergantung ke F7)
  └─ F8: Admin Dashboard & Rent Management

FASE 7: Polish
  └─ F9: UI Templates & Tailwind Styling
```

---

## F1 · Project Setup & Config

**Brief:** Siapkan seluruh boilerplate dan konfigurasi awal proyek sebelum menulis logika bisnis apapun.

### Yang dikerjakan:
- Install dependencies: `django`, `django-allauth`, `Pillow`, `python-decouple`, `midtransclient`
- Buat `requirements.txt`
- Setup `config/settings.py`: `INSTALLED_APPS`, `TEMPLATES[DIRS]`, `MEDIA_ROOT/URL`, `STATIC_ROOT`, `AUTH_USER_MODEL`
- Setup `config/urls.py`: root router + include `main.urls` + `allauth`
- Buat folder struktur: `templates/`, `static/`, `media/`, `main/models/`, `main/views/`, `main/forms/`, `main/services/`
- Setup Tailwind CSS (via CDN play untuk dev, atau Tailwind CLI)
- Konfigurasi `.env` via `python-decouple`: `SECRET_KEY`, `DEBUG`, `MIDTRANS_SERVER_KEY`, `MIDTRANS_CLIENT_KEY`

### Files yang dibuat/diubah:
| File | Action |
|---|---|
| `requirements.txt` | NEW |
| `.env` | NEW |
| `config/settings.py` | MODIFY |
| `config/urls.py` | MODIFY |
| `templates/base.html` | NEW |
| `static/css/` | NEW |

---

## F2 · Models & Migrations

**Brief:** Definisikan seluruh data model sesuai DB schema spec. Ini fondasi — semua fitur lain bergantung ke sini.

### Models yang dibuat:

#### `main/models/user.py` — `User(AbstractUser)`
- Field: `email` (unique login), `username`, `role` (ADMIN/RENTER)
- `is_staff` auto-sync via `save()` berdasarkan `role`
- `AUTH_USER_MODEL = 'main.User'` di settings

#### `main/models/customer_profile.py` — `CustomerProfile`
- `OneToOneField → User`
- Field: `full_name`, `phone_number`, `nik`, `sim_number`, `ktp_image`, `sim_image`, `address`
- Auto-create via `post_save` signal saat User baru dibuat dengan role RENTER

#### `main/models/car.py` — `Car`
- Field lengkap: `name`, `brand`, `license_plate`, `transmission`, `fuel_type`, `capacity`
- Pricing: `price_per_24h`, `driver_fee_per_24h`
- Status: `status` (ACTIVE/MAINTENANCE), `is_active` (soft-delete flag)

#### `main/models/booking.py` — `Booking`
- `booking_code` auto-generate (format: `MBL-YYYYMMDD-XXX`)
- `ForeignKey → User` (renter), `ForeignKey → Car` (PROTECT)
- Waktu: `start_time`, `end_time`
- Kalkulasi: `total_days`, `car_cost`, `driver_cost`, `total_price`
- Status choices: `PENDING_PAYMENT`, `PAID`, `COMPLETED`, `CANCELLED`
- `cancel_reason`, `notes`, `created_at`

#### `main/models/payment.py` — `Payment`
- `OneToOneField → Booking`
- Midtrans fields: `snap_token`, `snap_redirect_url`, `order_code`
- Status choices: `PENDING`, `SETTLED`, `EXPIRED`, `CANCELLED`, `FAILED`
- `paid_at`, `raw_response` (JSONField)

### Files yang dibuat:
| File | Action |
|---|---|
| `main/models/__init__.py` | NEW — export semua model |
| `main/models/user.py` | NEW |
| `main/models/customer_profile.py` | NEW |
| `main/models/car.py` | NEW |
| `main/models/booking.py` | NEW |
| `main/models/payment.py` | NEW |
| `main/models.py` | DELETE (replace with folder) |

---

## F3 · Authentication System

**Brief:** Sistem login/register manual (email+password) + Google OAuth2 via `django-allauth`. Dua jalur auth, satu sesi.

### Flow:
- **Manual:** `RegisterView` (POST) → buat `User` + `CustomerProfile` → redirect login  
- **Login:** `LoginView` (POST) → `django.contrib.auth.login()` → redirect ke `/`
- **Google OAuth2:** `allauth` handle otomatis di path `/auth/google/login/`
- **Logout:** `POST /auth/logout/`
- **Guard:** `login_required` decorator untuk semua halaman private
- **Role Guard:** Custom decorator/mixin `admin_required` untuk halaman admin

### Forms:
- `auth_forms.py`: `RegisterForm` (email, username, password1, password2), `LoginForm`

### Routes:
```
GET/POST  /auth/login/       → LoginView
GET/POST  /auth/register/    → RegisterView
POST      /auth/logout/      → LogoutView
GET       /auth/google/login → allauth handler
```

### Files yang dibuat:
| File | Action |
|---|---|
| `main/forms/auth_forms.py` | NEW |
| `main/views/auth_views.py` | NEW |
| `templates/account/login.html` | NEW |
| `templates/account/register.html` | NEW |

---

## F4 · Car Management (Admin CRUD)

**Brief:** Admin bisa tambah, edit, lihat, dan non-aktifkan (soft-delete) mobil. Admin juga bisa ubah status operasional (ACTIVE/MAINTENANCE).

### Fitur:
- **List:** Tabel semua mobil dengan kolom status + tombol aksi
- **Create:** Form tambah mobil baru dengan upload foto (`main_image`)
- **Update:** Form edit data mobil + ganti foto
- **Soft Delete:** POST endpoint set `is_active=False` (bukan hapus dari DB)
- **Status Toggle:** Ubah `status` antara `ACTIVE` ↔ `MAINTENANCE`
- **Guard:** Semua route wajib `admin_required`

### Forms:
- `car_forms.py`: `CarForm` (semua field Car kecuali `is_active`)

### Routes:
```
GET       /admin-dashboard/cars/            → AdminCarListView
GET/POST  /admin-dashboard/cars/add/        → AdminCarCreateView
GET/POST  /admin-dashboard/cars/<pk>/edit/  → AdminCarUpdateView
POST      /admin-dashboard/cars/<pk>/delete/ → AdminCarDeleteView (soft)
```

### Files yang dibuat:
| File | Action |
|---|---|
| `main/forms/car_forms.py` | NEW |
| `main/views/admin_views.py` | NEW (partial) |
| `templates/admin/car_list.html` | NEW |
| `templates/admin/car_form.html` | NEW |

---

## F5 · Customer Profile & Document Upload

**Brief:** Customer bisa edit data diri dan upload foto KTP + SIM A untuk verifikasi serah terima kunci.

### Fitur:
- **View/Edit Profile:** `full_name`, `phone_number`, `address`
- **Upload Docs:** Upload `ktp_image` → `media/documents/ktp/` & `sim_image` → `media/documents/sim/`
- `CustomerProfile` auto-create via signal saat registrasi

### Forms:
- `profile_forms.py`: `ProfileForm` (edit data diri), `DocumentUploadForm` (KTP + SIM)

### Routes:
```
GET/POST  /profile/   → CustomerProfileView
```

### Files yang dibuat:
| File | Action |
|---|---|
| `main/forms/profile_forms.py` | NEW |
| `main/views/auth_views.py` | MODIFY (tambah ProfileView) |
| `templates/account/profile.html` | NEW |

---

## F6 · Car Catalog & Detail (Public)

**Brief:** Halaman publik yang menampilkan katalog mobil tersedia untuk disewa. Customer bisa filter dan lihat detail mobil.

### Fitur:
- **Landing Page:** Hero section + featured cars (3-4 mobil `is_active=True, status=ACTIVE`)
- **Car List:** Grid semua mobil aktif, filter by transmisi/kapasitas/harga
- **Car Detail:** Foto, spesifikasi lengkap, harga, opsi driver, form pilih tanggal/jam sewa
- **Availability Display:** Tampilkan slot yang sudah terisi (dari booking PAID/PENDING_PAYMENT)

### Routes:
```
GET  /           → LandingPageView
GET  /cars/      → CarListView
GET  /cars/<pk>/ → CarDetailView
```

### Files yang dibuat:
| File | Action |
|---|---|
| `main/views/car_views.py` | NEW |
| `templates/customer/landing.html` | NEW |
| `templates/customer/car_list.html` | NEW |
| `templates/customer/car_detail.html` | NEW |

---

## F7 · Booking Engine + Midtrans Payment

**Brief:** Inti bisnis sistem. Menangani seluruh alur pemesanan: validasi jadwal, kalkulasi harga, buat transaksi Midtrans, terima webhook, dan pembatalan.

### Sub-fitur:

#### 7a. Booking Service (`main/services/booking_service.py`)
- `check_overlap(car_id, start_time, end_time)` → query DB, return True jika konflik
- `calculate_price(car, start_time, end_time, with_driver)` → hitung `total_days`, `car_cost`, `driver_cost`, `total_price`
- `generate_booking_code()` → format `MBL-YYYYMMDD-XXX`
- `sync_booking_status(payment)` → update `Booking.status` berdasarkan `Payment.status`

#### 7b. Payment Service (`main/services/payment_service.py`)
- `create_snap_transaction(booking)` → call Midtrans API, dapat `snap_token`
- `validate_webhook_signature(payload)` → validasi SHA512 signature dari Midtrans
- Handle status: `settlement` → SETTLED, `expire` → EXPIRED, `cancel`/`deny` → FAILED

#### 7c. Create Booking View
- GET: Tampilkan form booking (dengan car detail + date picker)
- POST: Validasi overlap → hitung harga → buat `Booking` (status: PENDING_PAYMENT) → buat `Payment` → call Midtrans → redirect ke halaman bayar

#### 7d. Payment Checkout View
- GET: Tampilkan Midtrans Snap JS widget dengan `snap_token`
- Handle redirect setelah payment (success/failure/pending)

#### 7e. Webhook Handler
- `POST /payments/midtrans-webhook/`
- Validasi signature → update `Payment.status` → call `sync_booking_status()`
- Return 200 OK ke Midtrans

#### 7f. Customer Cancel Booking
- Hanya bisa cancel jika status `PENDING_PAYMENT`
- Set `Booking.status = CANCELLED`, `Payment.status = CANCELLED`

### Forms:
- `booking_forms.py`: `BookingForm` (start_time, end_time, with_driver, notes)

### Routes:
```
GET/POST  /rents/create/<car_id>/           → CreateBookingView
GET       /rents/payment/<booking_id>/      → PaymentCheckoutView
GET       /rents/history/                   → CustomerRentHistoryView
POST      /rents/<booking_id>/cancel/       → CancelBookingView
POST      /payments/midtrans-webhook/       → MidtransWebhookView
```

### Files yang dibuat:
| File | Action |
|---|---|
| `main/services/booking_service.py` | NEW |
| `main/services/payment_service.py` | NEW |
| `main/forms/booking_forms.py` | NEW |
| `main/views/booking_views.py` | NEW |
| `main/views/webhook_views.py` | NEW |
| `templates/customer/booking_create.html` | NEW |
| `templates/customer/payment_checkout.html` | NEW |
| `templates/customer/rent_history.html` | NEW |

---

## F8 · Admin Dashboard & Rent Management

**Brief:** Dashboard terpusat untuk Owner. Lihat statistik ringkas, histori semua booking, daftar customer, dan batalkan sewa darurat.

### Fitur:
- **Dashboard Home:** Stats card (total booking aktif, total revenue, total mobil, total customer)
- **Rent History:** Tabel semua booking dari semua customer (filter by status/tanggal)
- **Renter List:** Daftar semua customer yang pernah booking
- **Admin Cancel:** Form cancel dengan wajib isi `cancel_reason`, bisa cancel status `PENDING_PAYMENT` atau `PAID`

### Routes:
```
GET   /admin-dashboard/                           → AdminDashboardView
GET   /admin-dashboard/rents/                     → AdminRentHistoryView
GET   /admin-dashboard/renters/                   → AdminRenterListView
POST  /admin-dashboard/rents/<booking_id>/cancel/ → AdminCancelRentView
```

### Files yang dibuat:
| File | Action |
|---|---|
| `main/views/admin_views.py` | MODIFY (tambah dashboard + rent views) |
| `templates/admin/dashboard.html` | NEW |
| `templates/admin/rent_history.html` | NEW |
| `templates/admin/renter_list.html` | NEW |
| `templates/admin/cancel_form.html` | NEW |

---

## F9 · UI Templates & Tailwind Styling

**Brief:** Polish visual semua halaman. Base layout, navbar, footer, komponen reusable (card, modal, alert, badge status).

### Yang dikerjakan:
- `templates/base.html`: Navbar (logo + menu customer/admin based on role), footer
- `templates/components/car_card.html`: Card mobil untuk catalog
- `templates/components/status_badge.html`: Badge berwarna untuk status booking/payment
- `templates/components/alert.html`: Flash message (success/error/warning)
- `templates/components/modal_confirm.html`: Modal konfirmasi cancel / delete
- Tailwind utility classes konsisten di semua template
- Alpine.js untuk: date picker interaksi, modal toggle, dropdown menu

---

## Ringkasan Fitur vs PRD

| PRD ID | Nama Fitur | Fase | Status |
|---|---|---|---|
| ADM-01 | Admin Authentication | F3 | — |
| ADM-02 | Car Management CRUD | F4 | — |
| ADM-03 | Car Operational Control | F4 | — |
| ADM-04 | Read Rent History | F8 | — |
| ADM-05 | Read Renter List | F8 | — |
| ADM-06 | Admin Cancel Rent | F8 | — |
| CUS-01 | Customer Auth + Google OAuth2 | F3 | — |
| CUS-02 | Profile Management | F5 | — |
| CUS-03 | Upload Verification Docs | F5 | — |
| CUS-04 | View Car Catalog | F6 | — |
| CUS-05 | View Car Detail | F6 | — |
| CUS-06 | Create Booking | F7 | — |
| CUS-07 | Create Payment (Midtrans) | F7 | — |
| CUS-08 | View Payment Status | F7 | — |
| CUS-09 | View Rent History | F7 | — |
| CUS-10 | Customer Cancel Rent | F7 | — |

**Total: 16 fitur PRD → 9 fase implementasi**

---

## Catatan Risiko

> AUTH_USER_MODEL harus di-set di settings.py SEBELUM migration pertama. Kalau tidak, migration akan gagal dan butuh reset DB.

> Google OAuth2 butuh Google Cloud Console credentials (GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET). Siapkan sebelum mulai F3.

> Midtrans Webhook butuh public URL untuk testing. Gunakan ngrok atau localtunnel di dev environment.
