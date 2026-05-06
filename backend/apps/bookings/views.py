from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Booking
from .serializers import BookingSerializer, CreateBookingSerializer
from .services import BookingError, BookingService


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    http_method_names = ["get", "post", "patch", "delete"]
    filterset_fields = ["status", "listing", "guest"]
    ordering_fields = ["check_in", "created_at"]

    def get_queryset(self):
        user = self.request.user
        qs = Booking.objects.select_related("listing", "guest")
        if getattr(user, "role", "") == "admin":
            return qs
        # Hosts see bookings on their listings; guests see their own bookings
        return qs.filter(listing__host=user) | qs.filter(guest=user)

    def create(self, request, *args, **kwargs):
        ser = CreateBookingSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        try:
            booking = BookingService().create_booking(
                guest=request.user,
                listing_id=ser.validated_data["listing_id"],
                check_in=ser.validated_data["check_in"],
                check_out=ser.validated_data["check_out"],
                guest_count=ser.validated_data["guest_count"],
            )
        except BookingError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        booking = self.get_object()
        BookingService().confirm(booking)
        return Response(BookingSerializer(booking).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        booking = self.get_object()
        BookingService().cancel(booking)
        return Response(BookingSerializer(booking).data)
