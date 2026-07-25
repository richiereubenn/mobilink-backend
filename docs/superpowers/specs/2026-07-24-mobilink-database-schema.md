# Database Schema Specification
## Mobilink - Single-Owner Web Car Rental System

* **Document Version:** 1.0.0
* **Date:** 2026-07-24

---

## 1. Entity Relationship Diagram (Conceptual)

```text
+---------------+       1:1       +------------------+
|     User      | <-------------> | CustomerProfile  |
+---------------+                 +------------------+
        |                                   
        | 1:N                               
        v                                   
+---------------+       1:1       +------------------+
|    Booking    | <-------------> |     Payment      |
+---------------+                 +------------------+
        | N:1                               
        v                                   
+---------------+
|      Car      |
+---------------+
```

---

## 2. Table Specifications & Data Models

### A. Table `User` (Custom User Model)
* **Model Class:** `User(AbstractUser)`
* **Deskripsi:** Menyimpan data kredensial dan peran pengguna sistem (Admin vs Renter).

| Field Name | Data Type | Attributes | Deskripsi |
|---|---|---|---|
| `id` | BigAutoField | Primary Key | ID Unik User |
| `email` | EmailField | Unique, Required | Email utama (digunakan untuk login) |
| `username` | CharField(150) | Unique, Required | Username untuk identifikasi akun |
| `role` | CharField(10) | Choices: `ADMIN`, `RENTER` | Hak akses pengguna. **Sumber kebenaran tunggal untuk permission.** `is_staff` di-sync otomatis via `save()` — `True` jika `role=ADMIN`. |
| `is_active` | BooleanField | Default: True | Keaktifan akun |
| `is_staff` | BooleanField | Auto-synced dari `role` | Akses Django admin portal. **Jangan set manual** — selalu ikut `role`. |

---

### B. Table `CustomerProfile`
* **Model Class:** `CustomerProfile`
* **Deskripsi:** Menyimpan informasi identitas tambahan dan berkas KTP/SIM penyewa.

| Field Name | Data Type | Attributes | Deskripsi |
|---|---|---|---|
| `id` | BigAutoField | Primary Key | ID Profil |
| `user` | OneToOneField(User) | CASCADE, Related: `profile` | Relasi ke model User. *(DB column otomatis: `user_id`)* |
| `full_name` | CharField(150) | Required | Nama lengkap penyewa |
| `phone_number` | CharField(20) | Blankable | Nomor Telepon / WhatsApp |
| `nik` | CharField(20) | Blankable | Nomor Induk Kependudukan (KTP) |
| `sim_number` | CharField(30) | Blankable | Nomor SIM A |
| `ktp_image` | ImageField | Upload: `documents/ktp/` | Foto file scan KTP |
| `sim_image` | ImageField | Upload: `documents/sim/` | Foto file scan SIM A |
| `address` | TextField | Blankable | Alamat Domisili |

---

### C. Table `Car`
* **Model Class:** `Car`
* **Deskripsi:** Menyimpan inventaris armada kendaraan sewa.

| Field Name | Data Type | Attributes | Deskripsi |
|---|---|---|---|
| `id` | BigAutoField | Primary Key | ID Mobil |
| `name` | CharField(100) | Required | Nama mobil (cth: "Toyota Avanza Veloz") |
| `brand` | CharField(50) | Required | Merk pabrikan (cth: "Toyota") |
| `license_plate` | CharField(20) | Unique, Required | Plat nomor registrasi |
| `transmission` | CharField(10) | Choices: `MANUAL`, `AUTOMATIC` | Jenis transmisi mobil |
| `fuel_type` | CharField(15) | Choices: `BENZINE`, `DIESEL`, `ELECTRIC` | Jenis bahan bakar |
| `capacity` | IntegerField | Required | Kapasitas jumlah kursi |
| `price_per_24h` | DecimalField(10,2)| Required | Tarif sewa kendaraan per 24 jam |
| `driver_fee_per_24h`| DecimalField(10,2)| Required | Biaya tambahan jasa supir per 24 jam |
| `main_image` | ImageField | Upload: `cars/` | Foto utama tampilan mobil |
| `description` | TextField | Blankable | Deskripsi & fasilitas mobil |
| `status` | CharField(15) | Choices: `ACTIVE`, `MAINTENANCE` | Status operasional (MAINTENANCE = tidak bisa disewa sementara, tetap di inventaris) |
| `is_active` | BooleanField | Default: True | Soft-delete flag (False = disembunyikan permanen dari sistem) |

---

### D. Table `Booking`
* **Model Class:** `Booking`
* **Deskripsi:** Menyimpan transaksi pemesanan sewa mobil oleh pelanggan dengan kunci slot tanggal/jam.

| Field Name | Data Type | Attributes | Deskripsi |
|---|---|---|---|
| `id` | BigAutoField | Primary Key | ID Booking |
| `booking_code` | CharField(20) | Unique, Indexed | Kode unik transaksi (cth: `MBL-20260724-001`) |
| `renter` | ForeignKey(User) | CASCADE | Akun penyewa mobil |
| `car` | ForeignKey(Car) | PROTECT | Mobil yang dipesan |
| `start_time` | DateTimeField | Required | Tanggal & jam mulai sewa |
| `end_time` | DateTimeField | Required | Tanggal & jam selesai sewa |
| `with_driver` | BooleanField | Default: False | Opsi penambahan driver |
| `total_days` | IntegerField | Required | Jumlah durasi (dalam blok 24 jam) |
| `car_cost` | DecimalField(10,2)| Required | Total biaya sewa mobil |
| `driver_cost` | DecimalField(10,2)| Required | Total biaya sewa driver |
| `total_price` | DecimalField(10,2)| Required | Total biaya keseluruhan transaksi |
| `status` | CharField(20) | Choices: `PENDING_PAYMENT`, `PAID`, `COMPLETED`, `CANCELLED` | Status pemesanan |
| `cancel_reason` | TextField | Blankable, Nullable | Alasan pembatalan (diisi Admin, wajib jika Admin cancel) |
| `notes` | TextField | Blankable, Nullable | Catatan khusus dari pelanggan |
| `created_at` | DateTimeField | Auto Now Add | Waktu pemesanan dibuat |

---

### E. Table `Payment`
* **Model Class:** `Payment`
* **Deskripsi:** Menyimpan status transaksi pembayaran Midtrans.

| Field Name | Data Type | Attributes | Deskripsi |
|---|---|---|---|
| `id` | BigAutoField | Primary Key | ID Pembayaran |
| `booking` | OneToOneField(Booking) | CASCADE, Related: `payment` | Transaksi booking terkait. *(DB column otomatis: `booking_id`)* |
| `order_code` | CharField(100) | Unique | Kode order unik untuk Midtrans (cth: `PAY-MBL-20260724-001`) |
| `snap_token` | CharField(255) | Blankable | Token Snap Midtrans (untuk JS Widget) |
| `snap_redirect_url` | URLField | `blank=True, null=True` | Redirect URL Midtrans (fallback jika JS widget gagal) |
| `gross_amount` | DecimalField(10,2)| Required | Biaya yang ditagihkan |
| `payment_type` | CharField(50) | Blankable, Nullable | Metode bayar (QRIS/BCA VA/dll) |
| `status` | CharField(20) | Choices: `PENDING`, `SETTLED`, `EXPIRED`, `CANCELLED`, `FAILED` | Status transaksi pembayaran |
| `paid_at` | DateTimeField | Nullable, Blankable | Tanggal & jam dana diterima |
| `raw_response` | JSONField | Nullable, Blankable | Response payload dari Webhook Midtrans |

---
