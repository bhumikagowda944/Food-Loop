"""accounts: models. Accounts squad: users, roles, organizations, login."""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
    RegexValidator,
)
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def get_by_natural_key(self, email):
        # Normalize email to support case-insensitive login.
        return self.get(email=email.strip().lower())

    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Email is required")
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("status", User.Status.ACTIVE)

        if extra["is_staff"] is not True:
            raise ValueError("Superuser must have is_staff=True")
        if extra["is_superuser"] is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(email, password, **extra)


class User(AbstractUser):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACTIVE = "active", "Active"
        REJECTED = "rejected", "Rejected"
        SUSPENDED = "suspended", "Suspended"

    username = None
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, unique=True, null=True, blank=True)
    consent_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    is_email_verified = models.BooleanField(default=False)

    organization = models.ForeignKey(
        "Organization",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def clean(self):
        super().clean()
        self.email = self.email.lower()

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        self.phone = self.phone or None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email


class OrgType(models.TextChoices):
    RESTAURANT = "restaurant", "Restaurant"
    BAR = "bar", "Bar"
    DHABA = "dhaba", "Dhaba"
    CAFE = "cafe", "Cafe"
    BAKERY = "bakery", "Bakery"
    HOTEL = "hotel", "Hotel"
    CLOUD_KITCHEN = "cloud_kitchen", "Cloud Kitchen"
    STALL = "stall", "Stall"
    CATERER = "caterer", "Caterer"
    EVENT_HOST = "event_host", "Event Host"
    NGO = "ngo", "NGO"
    SHELTER = "shelter", "Shelter"
    ORPHANAGE = "orphanage", "Orphanage"
    COMMUNITY_KITCHEN = "community_kitchen", "Community Kitchen"


class AccountStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACTIVE = "active", "Active"
    REJECTED = "rejected", "Rejected"


class Organization(models.Model):
    name = models.CharField(max_length=150)
    type = models.CharField(max_length=32, choices=OrgType.choices)
    license_no = models.CharField(max_length=80, blank=True)
    address = models.TextField()
    area = models.CharField(max_length=100)

    pincode = models.CharField(
        max_length=6,
        validators=[
            RegexValidator(
                regex=r"^\d{6}$",
                message="Pincode must contain exactly 6 digits.",
            )
        ],
    )

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(-90), MaxValueValidator(90)],
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(-180), MaxValueValidator(180)],
    )

    accepts_food = models.BooleanField(default=True)
    daily_capacity = models.PositiveIntegerField(null=True, blank=True)

    status = models.CharField(
        max_length=16,
        choices=AccountStatus.choices,
        default=AccountStatus.PENDING,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(latitude__isnull=True) | (models.Q(latitude__gte=-90) & models.Q(latitude__lte=90))
                ),
                name="chk_org_lat_range",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(longitude__isnull=True) | (models.Q(longitude__gte=-180) & models.Q(longitude__lte=180))
                ),
                name="chk_org_lng_range",
            ),
        ]
        indexes = [
            models.Index(
                fields=["latitude", "longitude"],
                name="idx_org_lat_lng",
            ),
        ]

    def __str__(self):
        return self.name
