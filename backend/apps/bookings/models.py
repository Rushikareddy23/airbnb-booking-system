from decimal import Decimal

from django.conf import settings
from django.db import models


class BookingStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    CONFIRMED = "confirmed", "Confirmed"
    CANCELLED = "cancelled", "Cancelled"
    COMPLETED = "completed", "Completed"


class Booking(models.Model):
    listing = models.ForeignKey(
        "listings.Listing", on_delete=models.PROTECT, related_name="bookings"
    )
    guest = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings"
    )
    check_in = models.DateField()
    check_out = models.DateField()
    guest_count = models.PositiveSmallIntegerField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    status = models.CharField(max_length=20, choices=BookingStatus.choices, default=BookingStatus.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["listing", "check_in", "check_out"]),
            models.Index(fields=["status"]),
            models.Index(fields=["guest"]),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(check_out__gt=models.F("check_in")),
                name="checkout_after_checkin",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.guest} → {self.listing} ({self.check_in} to {self.check_out})"

    @property
    def nights(self) -> int:
        return (self.check_out - self.check_in).days


class Payment(models.Model):
    """Simulated payment record (no real Stripe integration in this demo)."""
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="payment")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, default="card")
    status = models.CharField(max_length=20, default="paid")
    paid_at = models.DateTimeField(auto_now_add=True)
