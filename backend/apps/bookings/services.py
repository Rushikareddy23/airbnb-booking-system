"""Service layer — booking creation orchestrates Factory + availability check."""
from __future__ import annotations

import logging
from datetime import date

import requests
from django.conf import settings
from django.db import transaction

from apps.listings.models import Listing
from apps.users.models import User

from .events import BookingEvent, publish
from .factory import BookingFactory
from .models import Booking, BookingStatus

log = logging.getLogger(__name__)


class BookingError(Exception):
    pass


class BookingService:
    @transaction.atomic
    def create_booking(
        self,
        *,
        guest: User,
        listing_id: int,
        check_in: date,
        check_out: date,
        guest_count: int,
    ) -> Booking:
        # Lock the listing row to prevent race conditions
        listing = Listing.objects.select_for_update().get(pk=listing_id)
        if not listing.is_active:
            raise BookingError("Listing is not active.")
        if guest_count > listing.max_guests:
            raise BookingError(f"Listing only accommodates {listing.max_guests} guests.")
        if check_out <= check_in:
            raise BookingError("Check-out must be after check-in.")

        if not self._is_available(listing.id, check_in, check_out):
            raise BookingError("Listing is not available for those dates.")

        strategy = BookingFactory.for_listing(listing)
        booking = strategy.create(guest, listing, check_in, check_out, guest_count)
        publish(BookingEvent.CREATED, booking=booking)
        if booking.status == BookingStatus.CONFIRMED:
            publish(BookingEvent.CONFIRMED, booking=booking)
        return booking

    def confirm(self, booking: Booking) -> Booking:
        booking.status = BookingStatus.CONFIRMED
        booking.save()
        publish(BookingEvent.CONFIRMED, booking=booking)
        return booking

    def cancel(self, booking: Booking) -> Booking:
        booking.status = BookingStatus.CANCELLED
        booking.save()
        publish(BookingEvent.CANCELLED, booking=booking)
        return booking

    def _is_available(self, listing_id: int, check_in: date, check_out: date) -> bool:
        """Ask the Go availability microservice. Falls back to local check on failure."""
        try:
            r = requests.get(
                f"{settings.AVAILABILITY_SERVICE_URL}/availability",
                params={
                    "listing_id": listing_id,
                    "check_in": check_in.isoformat(),
                    "check_out": check_out.isoformat(),
                },
                timeout=2.0,
            )
            r.raise_for_status()
            return bool(r.json().get("available"))
        except Exception as exc:  # noqa: BLE001
            log.warning("availability service unreachable, falling back: %s", exc)
            return not Booking.objects.filter(
                listing_id=listing_id,
                status__in=[BookingStatus.PENDING, BookingStatus.CONFIRMED],
                check_in__lt=check_out,
                check_out__gt=check_in,
            ).exists()
