from django.db import models


class Car(models.Model):
    """
    Model kendaraan yang tersedia untuk disewa.
    is_active = soft-delete flag.
    status = kondisi operasional.
    """

    class Transmission(models.TextChoices):
        MANUAL = 'MANUAL', 'Manual'
        AUTOMATIC = 'AUTOMATIC', 'Automatic'

    class FuelType(models.TextChoices):
        BENZINE = 'BENZINE', 'Bensin'
        DIESEL = 'DIESEL', 'Diesel'
        ELECTRIC = 'ELECTRIC', 'Listrik'

    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Tersedia'
        MAINTENANCE = 'MAINTENANCE', 'Maintenance'

    # ── Identitas ──────────────────────────────────────────────────────────────
    name = models.CharField(max_length=100, help_text='Nama/varian mobil')
    brand = models.CharField(max_length=50, help_text='Merek mobil')
    license_plate = models.CharField(
        max_length=20,
        unique=True,
        help_text='Nomor plat kendaraan',
    )
    year = models.PositiveSmallIntegerField(help_text='Tahun produksi')

    # ── Spesifikasi ────────────────────────────────────────────────────────────
    transmission = models.CharField(
        max_length=10,
        choices=Transmission.choices,
        default=Transmission.AUTOMATIC,
    )
    fuel_type = models.CharField(
        max_length=15,
        choices=FuelType.choices,
        default=FuelType.BENZINE,
    )
    capacity = models.PositiveSmallIntegerField(
        default=4,
        help_text='Kapasitas penumpang (termasuk driver)',
    )
    description = models.TextField(blank=True)

    # ── Media ──────────────────────────────────────────────────────────────────
    main_image = models.ImageField(
        upload_to='cars/',
        blank=True,
        null=True,
        help_text='Foto utama kendaraan',
    )

    # ── Harga ──────────────────────────────────────────────────────────────────
    price_per_24h = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text='Harga sewa per 24 jam (tanpa driver)',
    )
    driver_fee_per_24h = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text='Biaya driver per 24 jam',
    )

    # ── Status ─────────────────────────────────────────────────────────────────
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    is_active = models.BooleanField(
        default=True,
        help_text='False = soft-deleted (tidak tampil di katalog)',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.brand} {self.name} ({self.license_plate})"

    @property
    def is_available(self):
        """True jika mobil aktif dan tidak dalam maintenance."""
        return self.is_active and self.status == self.Status.ACTIVE

    class Meta:
        verbose_name = 'Car'
        verbose_name_plural = 'Cars'
        ordering = ['brand', 'name']
