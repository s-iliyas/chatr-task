from rest_framework import serializers

from .models import Booking
from routes.models import Fare

from payments.serializers import PaymentSerializer
from routes.serializers import RouteSerializer, StopSerializer, FareLookupSerializer

class BookingCreateSerializer(FareLookupSerializer):

    def validate(self, data):
        data = super().validate(data)  
        fare = Fare.objects.filter(
            route=data["route"],
            start_stop=data["boarding_stop"],
            end_stop=data["destination_stop"],
        ).first()
        if fare is None:
            raise serializers.ValidationError("No fare available for this journey.")
        data["fare_paise"] = fare.amount_paise 
        return data

    def create(self, validated_data):
        return Booking.objects.create(
            user=self.context["request"].user,
            route=validated_data["route"],
            boarding_stop=validated_data["boarding_stop"],
            destination_stop=validated_data["destination_stop"],
            fare_paise=validated_data["fare_paise"],
            status="PENDING",
        )


class BookingSerializer(serializers.ModelSerializer):
    route = RouteSerializer(read_only=True)
    boarding_stop = StopSerializer(read_only=True)
    destination_stop = StopSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = [
            "reference", "route", "boarding_stop", "destination_stop",
            "fare_paise", "status", "created_at",
        ]


class BookingDetailSerializer(BookingSerializer):
    latest_payment = serializers.SerializerMethodField()

    class Meta(BookingSerializer.Meta):
        fields = BookingSerializer.Meta.fields + ["latest_payment"]

    def get_latest_payment(self, booking):
        payments = list(booking.payments.all())  # prefetched in the view
        if not payments:
            return None
        latest = max(payments, key=lambda p: p.created_at)
        return PaymentSerializer(latest).data