from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom User model.
    Login via email (bukan username).
    Role menentukan akses: ADMIN (owner) atau RENTER (customer).
    """

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        RENTER = 'RENTER', 'Renter'

    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.RENTER,
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def save(self, *args, **kwargs):
        # Jika user adalah superuser (dari createsuperuser), otomatis jadikan ADMIN & staff
        if self.is_superuser or self.role == self.Role.ADMIN:
            self.role = self.Role.ADMIN
            self.is_staff = True
        else:
            self.is_staff = False
        super().save(*args, **kwargs)

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_renter(self):
        return self.role == self.Role.RENTER

    def __str__(self):
        return f"{self.email} ({self.role})"

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
