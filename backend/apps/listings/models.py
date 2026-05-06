from decimal import Decimal

from django.conf import settings
from django.db import models


class PropertyType(models.TextChoices):
    APARTMENT = "apartment", "Apartment"
    HOUSE = "house", "House"
    CONDO = "condo", "Condo"
    LOFT = "loft", "Loft"
    CABIN = "cabin", "Cabin"
    VILLA = "villa", "Villa"


class Listing(models.Model):
    host = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="listings"
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    property_type = models.CharField(max_length=20, choices=PropertyType.choices)
    address = models.CharField(max_length=300)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    bedrooms = models.PositiveSmallIntegerField()
    bathrooms = models.DecimalField(max_digits=3, decimal_places=1)
    max_guests = models.PositiveSmallIntegerField()
    price_per_night = models.DecimalField(max_digits=8, decimal_places=2)
    cleaning_fee = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0"))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["city"]),
            models.Index(fields=["price_per_night"]),
            models.Index(fields=["host", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.title} — {self.city}"


class ListingImage(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="images")
    url = models.URLField()
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order"]


class Amenity(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="amenities")
    name = models.CharField(max_length=80)

    class Meta:
        unique_together = [("listing", "name")]
