from rest_framework import serializers

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.get_full_name", read_only=True)

    class Meta:
        model = Review
        fields = ["id", "booking", "listing", "author", "author_name", "rating", "body", "created_at"]
        read_only_fields = ["author", "created_at"]

    def validate_rating(self, value: int) -> int:
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be 1–5.")
        return value
