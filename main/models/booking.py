import uuid
from datetime import date
from django.db import models
from django.conf import settings


def generate_booking_code():
    """Generate kode booking unik format: MBL-YYYYMMDD-XXXX."""
    today = date.today().strftime('%Y%m%d')
    suffix = uuid.uuid4().hex[:6].upper()
    return f"MBL-{today}-{suffix}"


class Booking(models.Model):
    """
    Model pemesanan / transaksi sewa mobil.
    Satu booking = satu mobil + satu periode waktu sewa.
    """

    class Status(models.TextChoices):
        PENDING_PAYMENT = 'PENDING_PAYMENT', 'Menunggu Pembayaran'
        PAID = 'PAID', 'Lunas'
        COMPLETED = 'COMPLETED', 'Selesai'
        CANCELLED = 'CANCELLED', 'Dibatalkan'

    # ── Relasi ─────────────────────────────────────────────────────────────────
    renter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        help_text='Akun penyewa mobil',
    )
    car = models.ForeignKey(
        'Car',
        on_delete=models.PROTECT,
        related_name='bookings',
        help_text='Kendaraan yang dipesan',
    )

    # ── Kode Booking ───────────────────────────────────────────────────────────
    booking_code = models.CharField(
        max_length=25,
        unique=True,
        default=generate_booking_code,
        editable=False,
    )

    # ── Waktu Sewa ─────────────────────────────────────────────────────────────
    start_time = models.DateTimeField(help_text='Waktu mulai sewa')
    end_time = models.DateTimeField(help_text='Waktu selesai sewa')

    # ── Opsi ───────────────────────────────────────────────────────────────────
    with_driver = models.BooleanField(default=False, help_text='Sewa dengan driver?')

    # ── Kalkulasi Harga ────────────────────────────────────────────────────────
    total_days = models.IntegerField(
        default=1,
        help_text='Jumlah durasi sewa dalam blok 24 jam (dibulatkan ke atas)',
    )
    car_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text='Biaya kendaraan (total_days × price_per_24h)',
    )
    driver_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text='Biaya driver (total_days × driver_fee_per_24h)',
    )
    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text='Total biaya = car_cost + driver_cost',
    )

    # ── Status & Catatan ───────────────────────────────────────────────────────
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING_PAYMENT,
    )
    cancel_reason = models.TextField(
        blank=True,
        null=True,
        help_text='Alasan pembatalan (diisi Admin, wajib jika Admin cancel)',
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text='Catatan khusus dari pelanggan',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.booking_code} — {self.car} ({self.status})"

    @property
    def duration_hours(self):
        """Durasi sewa dalam jam."""
        delta = self.end_time - self.start_time
        return delta.total_seconds() / 3600

    class Meta:
        verbose_name = 'Booking'
        verbose_name_plural = 'Bookings'
        ordering = ['-created_at']
