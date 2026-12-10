from django.urls import path

from .views import PayBookingView, PayByUPIBookingView, PayBookingStatusView

urlpatterns = [
    path("bookings/<uuid:reference>/pay/", PayBookingView.as_view()),
    path("bookings/<uuid:reference>/pay/upi/", PayByUPIBookingView.as_view()),
    path("bookings/<uuid:reference>/pay/status/", PayBookingStatusView.as_view()),
]