"""Tests for the BookingFactory + strategies."""
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.contrib.auth.hashers import make_password

from apps.bookings.factory import (
    BookingFactory,
    InstantBookStrategy,
    RequestToBookStrategy,
)
from apps.bookings.models import Booking, BookingStatus
from apps.bookings.services import BookingError, BookingService
from apps.listings.models import Listing, PropertyType
from apps.users.models import Role, User


@pytest.fixture
def host(db):
    return User.objects.create(
        username="h", email="h@example.com", role=Role.HOST,
        password=make_password("pw"),
    )


@pytest.fixture
def guest(db):
    return User.objects.create(
        username="g", email="g@example.com", role=Role.GUEST,
        password=make_password("pw"),
    )


def make_listing(host, price: Decimal) -> Listing:
    return Listing.objects.create(
        host=host, title="Test", description="desc",
        property_type=PropertyType.APARTMENT,
        address="addr", city="SF", country="USA",
        latitude="37.7", longitude="-122.4",
        bedrooms=1, bathrooms=Decimal("1"), max_guests=2,
        price_per_night=price, cleaning_fee=Decimal("50"),
    )


def test_factory_picks_instant_book_for_cheap_listings(db, host):
    listing = make_listing(host, Decimal("100"))
    strategy = BookingFactory.for_listing(listing)
    assert isinstance(strategy, InstantBookStrategy)


def test_factory_picks_request_to_book_for_expensive_listings(db, host):
    listing = make_listing(host, Decimal("300"))
    strategy = BookingFactory.for_listing(listing)
    assert isinstance(strategy, RequestToBookStrategy)


def test_create_booking_auto_confirms_cheap_listing(db, host, guest):
    listing = make_listing(host, Decimal("100"))
    with patch.object(BookingService, "_is_available", return_value=True):
        booking = BookingService().create_booking(
            guest=guest, listing_id=listing.id,
            check_in=date(2026, 7, 1), check_out=date(2026, 7, 5),
            guest_count=2,
        )
    assert booking.status == BookingStatus.CONFIRMED
    # 4 nights × $100 + $50 cleaning = $450
    assert booking.total_amount == Decimal("450.00")


def test_create_booking_pending_for_expensive_listing(db, host, guest):
    listing = make_listing(host, Decimal("300"))
    with patch.object(BookingService, "_is_available", return_value=True):
        booking = BookingService().create_booking(
            guest=guest, listing_id=listing.id,
            check_in=date(2026, 8, 1), check_out=date(2026, 8, 3),
            guest_count=1,
        )
    assert booking.status == BookingStatus.PENDING


def test_create_booking_rejects_overcapacity(db, host, guest):
    listing = make_listing(host, Decimal("100"))
    with pytest.raises(BookingError, match="accommodates"):
        BookingService().create_booking(
            guest=guest, listing_id=listing.id,
            check_in=date(2026, 7, 1), check_out=date(2026, 7, 5),
            guest_count=99,
        )


def test_create_booking_rejects_overlap(db, host, guest):
    listing = make_listing(host, Decimal("100"))
    Booking.objects.create(
        listing=listing, guest=guest,
        check_in=date(2026, 7, 1), check_out=date(2026, 7, 7),
        guest_count=1, status=BookingStatus.CONFIRMED, total_amount=Decimal("700"),
    )
    # No mock for availability so it falls through to the local DB check
    with patch("apps.bookings.services.requests.get", side_effect=Exception("no service")):
        with pytest.raises(BookingError, match="not available"):
            BookingService().create_booking(
                guest=guest, listing_id=listing.id,
                check_in=date(2026, 7, 5), check_out=date(2026, 7, 9),
                guest_count=1,
            )
