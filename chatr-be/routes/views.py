from django.shortcuts import render

# Create your views here.
from django.db.models import Prefetch
from rest_framework import generics, filters
from rest_framework.exceptions import NotFound
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Route, Stop, Fare
from .serializers import (
    RouteSerializer, RouteDetailSerializer, FareLookupSerializer, FareSerializer,
)


class RoutePagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class RouteListView(generics.ListAPIView):
    serializer_class = RouteSerializer
    pagination_class = RoutePagination
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "agency"]

    def get_queryset(self):
        qs = Route.objects.filter(is_active=True).order_by("name", "is_ac")
        agency = self.request.query_params.get("agency")
        is_ac = self.request.query_params.get("is_ac")
        if agency:
            qs = qs.filter(agency__iexact=agency)
        if is_ac is not None:
            qs = qs.filter(is_ac=is_ac.lower() in ("true", "1", "t"))
        return qs


class RouteDetailView(generics.RetrieveAPIView):
    serializer_class = RouteDetailSerializer

    def get_queryset(self):
        return Route.objects.filter(is_active=True).prefetch_related(
            Prefetch("stops", queryset=Stop.objects.order_by("sequence"))
        )


class FareLookupView(APIView):
    def get(self, request):
        params = FareLookupSerializer(data=request.query_params)
        params.is_valid(raise_exception=True)
        data = params.validated_data

        fare = (
            Fare.objects.select_related("start_stop", "end_stop")
            .filter(
                route=data["route"],
                start_stop=data["boarding_stop"],
                end_stop=data["destination_stop"],
            )
            .first()
        )
        if fare is None:
            raise NotFound("No fare found for this stop pair.")
        return Response(FareSerializer(fare).data)