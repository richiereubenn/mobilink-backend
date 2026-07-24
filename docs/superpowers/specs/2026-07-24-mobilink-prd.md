# Product Requirement Document (PRD)
## Mobilink - Single-Owner Web Car Rental System

* **Document Version:** 1.0.0
* **Date:** 2026-07-24
* **Target Release:** MVP v1.0

---

## 1. Product Overview & Vision

**Mobilink** adalah platform sewa mobil online berbasis web milik pemilik tunggal (*single-owner rental business*). Sistem ini bertujuan untuk mengotomatisasi proses bisnis rental mobil, mulai dari penayangan armada mobil, pemesanan kendaraan, unggah identitas penyewa, hingga verifikasi pembayaran instan via payment gateway.

### Goal & Success Metrics
- **Mengurangi Proses Manual:** Otomatisasi konfirmasi pembayaran dan status pemesanan.
- **Transparansi Sewa:** Pelanggan dapat melihat rincian biaya sewa (24 jam) dan opsi supir secara jelas.
- **Kemudahan Manajemen:** Owner memiliki dashboard terpusat untuk mengontrol stok kendaraan, melihat riwayat rental, dan daftar pelanggan.

---

## 2. User Roles & Persona

### A. Owner / Admin (Internal)
* **Deskripsi:** Pengelola / pemilik bisnis rental mobil.
* **Tujuan:** Mengelola data kendaraan, melihat laporan transaksi, memantau riwayat penyewa, dan mengontrol pembatalan sewa.

### B. Renter (Customer / Pelanggan)
* **Deskripsi:** Masyarakat umum / wisatawan yang membutuhkan sewa mobil.
* **Tujuan:** Mencari mobil yang tersedia, memilih durasi sewa & opsi supir, mengunggah dokumen identitas (KTP/SIM), serta melakukan pembayaran cepat.

---

## 3. Feature Requirements Matrix

### 3.1 Owner / Admin Features (Internal Dashboard)
| ID | Nama Fitur | Deskripsi | Prioritas |
|---|---|---|---|
| **ADM-01** | Admin Authentication | Login aman khusus akun staff/admin. | Must Have |
| **ADM-02** | Car Management (CRUD) | Tambah, lihat, update data/foto/harga, dan **non-aktifkan** mobil. Penghapusan mobil bersifat **soft-delete** (`is_active=False`), bukan hard-delete, untuk menjaga integritas histori transaksi. | Must Have |
| **ADM-03** | Car Operational Control | Mengubah status operasional mobil (`ACTIVE`, `MAINTENANCE`). | Must Have |
| **ADM-04** | Read Rent History | Menampilkan tabel seluruh histori booking dari semua pelanggan. | Must Have |
| **ADM-05** | Read Renter List | Menampilkan daftar pelanggan yang pernah melakukan pemesanan. | Must Have |
| **ADM-06** | Admin Cancel Rent | Membatalkan pemesanan rental pada status (`PENDING_PAYMENT`, `PAID`) dengan wajib mengisi **alasan pembatalan** (cth: mobil rusak, force majeure). | Must Have |

### 3.2 Renter / Customer Features (Public Web)
| ID | Nama Fitur | Deskripsi | Prioritas |
|---|---|---|---|
| **CUS-01** | Customer Auth | Registrasi & Login manual (email/password) dan **Google OAuth2**. | Must Have |
| **CUS-02** | Profile Management | Mengedit data diri pelanggan (Nama, No. Telp, Alamat). | Must Have |
| **CUS-03** | Upload Verification Docs | Mengunggah foto KTP dan SIM A untuk syarat serah terima kunci. | Must Have |
| **CUS-04** | View Car Catalog | Melihat daftar mobil beserta ketersediaan jadwal slot sewa. | Must Have |
| **CUS-05** | View Car Detail | Melihat spesifikasi lengkap, foto, dan memilih slot tanggal/jam sewa. | Must Have |
| **CUS-06** | Create Rent / Booking | Memilih tanggal/jam sewa (durasi 24-jam) & opsional biaya supir dengan validasi jadwal bebas bentrok. | Must Have |
| **CUS-07** | Create Payment | Integrasi pembayaran instan via Midtrans Snap (QRIS, VA). | Must Have |
| **CUS-08** | View Payment Status | Memantau status pembayaran (*Pending*, *Paid*, *Expired*, *Failed*). | Must Have |
| **CUS-09** | View Rent History | Melihat daftar riwayat pemesanan milik akun sendiri. | Must Have |
| **CUS-10** | Customer Cancel Rent | Membatalkan pemesanan **hanya jika status masih `PENDING_PAYMENT`** (sebelum membayar). Setelah status `PAID`, Customer tidak dapat membatalkan sendiri. | Must Have |

---

## 4. Business Logic & Operational Rules

### 4.1 Perhitungan Durasi & Biaya Sewa
1. **Satuan Sewa:** Per 24 Jam.
2. **Formula Pembulatan Durasi:**
   $$\text{Durasi Hari} = \left\lceil \frac{\text{Jam Selesai} - \text{Jam Mulai}}{24 \text{ jam}} \right\rceil$$
3. **Formula Total Biaya:**
   $$\text{Total Harga} = (\text{Durasi Hari} \times \text{Tarif Mobil/24h}) + (\text{Jika +Driver: Durasi Hari} \times \text{Biaya Driver/24h})$$

### 4.2 Logika Pengecekan Jadwal Bentrok (Schedule Overlap Checking)
Sistem **tidak mengubah status mobil menjadi RENTED secara permanen**, karena mobil dapat disewa pelanggan lain pada tanggal/jam yang berbeda. 

Saat pelanggan memilih `start_time` dan `end_time`, sistem melakukan query validasi jadwal bentrok (*Overlap Validation*):
$$\text{Existing Booking Window: } [\text{start\_time}, \text{end\_time}] \text{ dengan status } \texttt{PAID} \text{ atau } \texttt{PENDING\_PAYMENT}$$
$$\text{Kondisi Overlap: } (\text{New Start} < \text{Existing End}) \text{ AND } (\text{New End} > \text{Existing Start})$$
Jika ada overlap, sistem menolak booking dan memberitahu pelanggan bahwa mobil telah terisi pada slot jam/tanggal tersebut.

### 4.3 Alur Pemesanan & Pembayaran
1. Pelanggan memilih rentang jam/tanggal $\rightarrow$ Sistem mengecek jadwal $\rightarrow$ Jika kosong, buat pesanan dengan status `PENDING_PAYMENT`.
2. Pelanggan membayar via widget Midtrans Snap.
3. Notifikasi webhook Midtrans diterima server:
   - Jika **Sukses (Settlement)**: Status Booking $\rightarrow$ `PAID` (Jadwal resmi terkunci).
   - Jika **Kedaluwarsa / Gagal (Expired/Failed)**: Status Booking $\rightarrow$ `CANCELLED` (Slot jadwal otomatis terbuka kembali).
4. Setelah masa sewa berakhir, Admin/Sistem menandai status booking menjadi `COMPLETED`.

### 4.4 Aturan Pembatalan Sewa (Cancellation Rules)

| Aktor | Kondisi Yang Diizinkan | Keterangan |
|---|---|---|
| **Renter** | Status `PENDING_PAYMENT` saja | Hanya bisa cancel sebelum membayar. |
| **Admin** | Status `PENDING_PAYMENT`, `PAID` | Bisa cancel kapanpun jika darurat, **wajib isi alasan** (cth: mobil rusak, force majeure). Slot jadwal akan otomatis terbuka kembali. |
| **Sistem (Otomatis)** | Webhook `expire`/`cancel` dari Midtrans | Otomatis cancel jika pembayaran kedaluwarsa, slot terbuka kembali. |

### 4.5 Alur Verifikasi Identitas (KTP & SIM)
- Pelanggan mengunggah foto KTP & SIM pada profil akun atau saat melakukan checkout booking.
- Dokumen fisik asli KTP akan dicocokkan kembali oleh Admin secara manual saat serah terima kunci kendaraan di lokasi.

---
