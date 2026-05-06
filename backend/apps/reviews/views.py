from rest_framework import viewsets

from .models import Review
from .serializers import ReviewSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.select_related("listing", "author", "booking").all()
    serializer_class = ReviewSerializer
    filterset_fields = ["listing", "rating"]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
