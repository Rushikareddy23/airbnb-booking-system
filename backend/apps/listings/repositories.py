"""Repository pattern for listings — keeps ORM out of services and views."""
from __future__ import annotations

from django.db.models import QuerySet

from .models import Listing


class ListingRepository:
    @staticmethod
    def search(
        city: str | None = None,
        property_type: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        guests: int | None = None,
    ) -> QuerySet[Listing]:
        qs = Listing.objects.filter(is_active=True).prefetch_related("images", "amenities")
        if city:
            qs = qs.filter(city__iexact=city)
        if property_type:
            qs = qs.filter(property_type=property_type)
        if min_price is not None:
            qs = qs.filter(price_per_night__gte=min_price)
        if max_price is not None:
            qs = qs.filter(price_per_night__lte=max_price)
        if guests is not None:
            qs = qs.filter(max_guests__gte=guests)
        return qs

    @staticmethod
    def for_host(host_id: int) -> QuerySet[Listing]:
        return Listing.objects.filter(host_id=host_id).prefetch_related("images")

    @staticmethod
    def get(listing_id: int) -> Listing:
        return Listing.objects.prefetch_related("images", "amenities").get(pk=listing_id)
