from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings


class CustomerProfile(models.Model):
    """
    Profil detail customer (renter).
    Auto-create via signal saat User baru dibuat dengan role RENTER.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    full_name = models.CharField(max_length=150, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    nik = models.CharField(
        max_length=20,
        blank=True,
        help_text='Nomor Induk Kependudukan (KTP)',
    )
    sim_number = models.CharField(
        max_length=30,
        blank=True,
        help_text='Nomor SIM A',
    )
    ktp_image = models.ImageField(
        upload_to='documents/ktp/',
        blank=True,
        null=True,
        help_text='Foto KTP',
    )
    sim_image = models.ImageField(
        upload_to='documents/sim/',
        blank=True,
        null=True,
        help_text='Foto SIM A',
    )
    address = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user.email}"

    @property
    def is_doc_complete(self):
        """Return True jika KTP dan SIM sudah diupload."""
        return bool(self.ktp_image and self.sim_image)

    class Meta:
        verbose_name = 'Customer Profile'
        verbose_name_plural = 'Customer Profiles'


# ── Signals ───────────────────────────────────────────────────────────────────

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_customer_profile(sender, instance, created, **kwargs):
    """Auto-create CustomerProfile saat User baru dibuat dengan role RENTER."""
    from main.models.user import User
    if created and instance.role == User.Role.RENTER:
        CustomerProfile.objects.create(user=instance)
