"""Factory pattern — different ways to create a booking.

The Factory chooses the right BookingStrategy based on the listing's policy.
This decouples the API view from the booking creation rules.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal

from apps.listings.models import Listing
from apps.users.models import User

from .models import Booking, BookingStatus


class BookingStrategy(ABC):
    @abstractmethod
    def create(
        self,
        guest: User,
        listing: Listing,
        check_in: date,
        check_out: date,
        guest_count: int,
    ) -> Booking:
        ...


class InstantBookStrategy(BookingStrategy):
    """Auto-confirms the booking without host approval."""

    def create(self, guest, listing, check_in, check_out, guest_count):
        nights = (check_out - check_in).days
        total = (listing.price_per_night * nights) + listing.cleaning_fee
        return Booking.objects.create(
            listing=listing, guest=guest,
            check_in=check_in, check_out=check_out, guest_count=guest_count,
            total_amount=total, status=BookingStatus.CONFIRMED,
        )


class RequestToBookStrategy(BookingStrategy):
    """Creates the booking in PENDING status — host must approve."""

    def create(self, guest, listing, check_in, check_out, guest_count):
        nights = (check_out - check_in).days
        total = (listing.price_per_night * nights) + listing.cleaning_fee
        return Booking.objects.create(
            listing=listing, guest=guest,
            check_in=check_in, check_out=check_out, guest_count=guest_count,
            total_amount=total, status=BookingStatus.PENDING,
        )


class BookingFactory:
    """Pick the right strategy based on the listing's properties.

    For this demo, listings with price_per_night < $200 are auto-instant-book;
    higher-priced listings require host approval. Real Airbnb has a much more
    nuanced policy, but the Factory pattern keeps adding new policies trivial.
    """

    INSTANT_BOOK_PRICE_THRESHOLD = Decimal("200")

    @classmethod
    def for_listing(cls, listing: Listing) -> BookingStrategy:
        if listing.price_per_night < cls.INSTANT_BOOK_PRICE_THRESHOLD:
            return InstantBookStrategy()
        return RequestToBookStrategy()
