from django.db import models


class Payment(models.Model):
    """
    Model transaksi pembayaran via Midtrans.
    OneToOne dengan Booking — satu booking satu payment record.
    """

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Menunggu Pembayaran'
        SETTLED = 'SETTLED', 'Berhasil'
        EXPIRED = 'EXPIRED', 'Kedaluwarsa'
        CANCELLED = 'CANCELLED', 'Dibatalkan'
        FAILED = 'FAILED', 'Gagal'

    # ── Relasi ─────────────────────────────────────────────────────────────────
    booking = models.OneToOneField(
        'Booking',
        on_delete=models.PROTECT,
        related_name='payment',
    )

    # ── Midtrans Fields ────────────────────────────────────────────────────────
    order_code = models.CharField(
        max_length=100,
        unique=True,
        help_text='Kode order unik untuk Midtrans (cth: PAY-MBL-20260724-001)',
    )
    snap_token = models.CharField(
        max_length=255,
        blank=True,
        help_text='Token Snap Midtrans (untuk JS Widget)',
    )
    snap_redirect_url = models.URLField(
        blank=True,
        null=True,
        help_text='Redirect URL Midtrans (fallback jika JS widget gagal)',
    )
    gross_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text='Biaya yang ditagihkan ke Midtrans',
    )
    payment_type = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text='Metode bayar dari Midtrans (QRIS/BCA VA/dll)',
    )

    # ── Status & Timestamp ─────────────────────────────────────────────────────
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    paid_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Waktu pembayaran dikonfirmasi (dari Midtrans webhook)',
    )

    # ── Raw Webhook Response ───────────────────────────────────────────────────
    raw_response = models.JSONField(
        null=True,
        blank=True,
        help_text='Raw JSON payload dari Midtrans webhook (untuk audit)',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment {self.order_code} — {self.status}"

    class Meta:
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['-created_at']
