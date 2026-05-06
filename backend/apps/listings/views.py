from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from .models import Listing
from .repositories import ListingRepository
from .serializers import ListingSerializer


class ListingViewSet(viewsets.ModelViewSet):
    serializer_class = ListingSerializer
    filterset_fields = ["city", "property_type", "max_guests"]
    search_fields = ["title", "description", "city", "country"]
    ordering_fields = ["price_per_night", "created_at"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        params = self.request.query_params
        return ListingRepository.search(
            city=params.get("city"),
            property_type=params.get("property_type"),
            min_price=float(params["min_price"]) if "min_price" in params else None,
            max_price=float(params["max_price"]) if "max_price" in params else None,
            guests=int(params["guests"]) if "guests" in params else None,
        )

    def perform_update(self, serializer):
        listing: Listing = self.get_object()
        if listing.host != self.request.user and self.request.user.role != "admin":
            raise PermissionDenied("Only the host can edit this listing.")
        serializer.save()

    def perform_destroy(self, instance: Listing):
        if instance.host != self.request.user and self.request.user.role != "admin":
            raise PermissionDenied("Only the host can delete this listing.")
        instance.delete()
