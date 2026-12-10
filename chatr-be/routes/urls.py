from django.urls import path

from .views import RouteListView, RouteDetailView, FareLookupView

urlpatterns = [
    path("routes/", RouteListView.as_view()),
    path("routes/<int:pk>/", RouteDetailView.as_view()),
    path("fares/", FareLookupView.as_view()),
]