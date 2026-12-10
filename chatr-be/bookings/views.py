from rest_framework import generics, status
from rest_framework.response import Response

from .models import Booking
from .serializers import (
    BookingCreateSerializer, BookingSerializer, BookingDetailSerializer,
)


class BookingListCreateView(generics.ListCreateAPIView):
    def get_queryset(self):
        return (
            Booking.objects.filter(user=self.request.user)
            .select_related("route", "boarding_stop", "destination_stop")
            .order_by("-created_at")
        )

    def get_serializer_class(self):
        return BookingCreateSerializer if self.request.method == "POST" else BookingSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class BookingDetailView(generics.RetrieveAPIView):
    serializer_class = BookingDetailSerializer
    lookup_field = "reference"

    def get_queryset(self):
        return (
            Booking.objects.filter(user=self.request.user)
            .select_related("route", "boarding_stop", "destination_stop")
            .prefetch_related("payments")
        )