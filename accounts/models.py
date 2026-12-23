from django.db import models

# Create your models here.

from django.db import models
from django.core.validators import (
    RegexValidator,
    MinValueValidator,
    MaxValueValidator,
)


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

    type = models.CharField(
        max_length=32,
        choices=OrgType.choices
    )

    license_no = models.CharField(
        max_length=80,
        blank=True
    )

    address = models.TextField()

    area = models.CharField(max_length=100)

    pincode = models.CharField(
        max_length=6,
        validators=[
            RegexValidator(
                regex=r"^\d{6}$",
                message="Pincode must contain exactly 6 digits."
            )
        ]
    )

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(-90),
            MaxValueValidator(90)
        ]
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(-180),
            MaxValueValidator(180)
        ]
    )

    accepts_food = models.BooleanField(default=True)

    daily_capacity = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=16,
        choices=AccountStatus.choices,
        default=AccountStatus.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
