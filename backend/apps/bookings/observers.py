"""Observers — what happens when bookings change state."""
from .events import BookingEvent, subscribe
from .models import BookingStatus, Payment


@subscribe(BookingEvent.CREATED)
def _maybe_charge_card(*, booking) -> None:
    """Simulate creating a payment record for confirmed bookings."""
    if booking.status == BookingStatus.CONFIRMED:
        Payment.objects.get_or_create(booking=booking, defaults={"amount": booking.total_amount})


@subscribe(BookingEvent.CONFIRMED)
def _send_confirmation_email(*, booking) -> None:
    """In a real app this hits SendGrid. Here we just log it."""
    import logging
    logging.getLogger(__name__).info(
        "[email] Booking confirmed for %s at %s (%s nights, $%s)",
        booking.guest.email, booking.listing.title, booking.nights, booking.total_amount,
    )


@subscribe(BookingEvent.CANCELLED)
def _refund_card(*, booking) -> None:
    """Mark associated payment as refunded."""
    if hasattr(booking, "payment"):
        booking.payment.status = "refunded"
        booking.payment.save()
