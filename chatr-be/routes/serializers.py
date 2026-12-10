from rest_framework import serializers

from .models import Route, Stop, Fare


class StopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stop
        fields = ["id", "code", "name", "latitude", "longitude", "sequence"]


class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = ["id", "source_route_id", "name", "agency", "is_ac", "num_of_stops"]


class RouteDetailSerializer(RouteSerializer):
    stops = StopSerializer(many=True, read_only=True)

    class Meta(RouteSerializer.Meta):
        fields = RouteSerializer.Meta.fields + ["stops"]


class FareLookupSerializer(serializers.Serializer):
    route = serializers.PrimaryKeyRelatedField(queryset=Route.objects.filter(is_active=True))
    boarding_stop = serializers.PrimaryKeyRelatedField(queryset=Stop.objects.all())
    destination_stop = serializers.PrimaryKeyRelatedField(queryset=Stop.objects.all())

    def validate(self, data):
        route = data["route"]
        boarding = data["boarding_stop"]
        destination = data["destination_stop"]

        if boarding.route_id != route.id or destination.route_id != route.id:
            raise serializers.ValidationError("Both stops must belong to the selected route.")
        if boarding.sequence >= destination.sequence:
            raise serializers.ValidationError("Boarding stop must come before the destination stop.")
        return data


class FareSerializer(serializers.ModelSerializer):
    route = serializers.IntegerField(source="route_id")
    boarding_stop = StopSerializer(source="start_stop")
    destination_stop = StopSerializer(source="end_stop")

    class Meta:
        model = Fare
        fields = ["route", "boarding_stop", "destination_stop", "amount_paise"]