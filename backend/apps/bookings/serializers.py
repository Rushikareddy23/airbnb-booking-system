from rest_framework import serializers

from .models import Booking


class BookingSerializer(serializers.ModelSerializer):
    listing_title = serializers.CharField(source="listing.title", read_only=True)
    listing_city = serializers.CharField(source="listing.city", read_only=True)
    guest_name = serializers.CharField(source="guest.get_full_name", read_only=True)
    nights = serializers.IntegerField(read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id", "listing", "listing_title", "listing_city", "guest", "guest_name",
            "check_in", "check_out", "guest_count", "nights", "total_amount",
            "status", "created_at",
        ]
        read_only_fields = ["guest", "total_amount", "status", "created_at"]


class CreateBookingSerializer(serializers.Serializer):
    listing_id = serializers.IntegerField()
    check_in = serializers.DateField()
    check_out = serializers.DateField()
    guest_count = serializers.IntegerField(min_value=1)
