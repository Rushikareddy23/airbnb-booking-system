from rest_framework import serializers

from .models import Amenity, Listing, ListingImage


class ListingImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ListingImage
        fields = ["id", "url", "caption", "order"]


class AmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenity
        fields = ["id", "name"]


class ListingSerializer(serializers.ModelSerializer):
    images = ListingImageSerializer(many=True, read_only=True)
    amenities = AmenitySerializer(many=True, read_only=True)
    host_name = serializers.CharField(source="host.get_full_name", read_only=True)

    class Meta:
        model = Listing
        fields = [
            "id", "host", "host_name", "title", "description", "property_type",
            "address", "city", "country", "latitude", "longitude",
            "bedrooms", "bathrooms", "max_guests", "price_per_night", "cleaning_fee",
            "is_active", "images", "amenities", "created_at",
        ]
        read_only_fields = ["host", "host_name", "created_at"]

    def create(self, validated_data: dict) -> Listing:
        validated_data["host"] = self.context["request"].user
        return super().create(validated_data)
