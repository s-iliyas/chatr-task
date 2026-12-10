import logging

from django.db import transaction

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Payment
from bookings.models import Booking

from .serializers import PaymentSerializer, PaymentTransactionSerializer
from .tasks import check_payment

from . import gateway
from .gateway import PaymentAPIError

logger = logging.getLogger(__name__)

class PayBookingView(APIView):
    payment_method = "upi"

    def get_payable(self, request, reference):
        with transaction.atomic():
            booking = (
                Booking.objects.select_for_update(of=("self",))
                .filter(reference=reference, user=request.user)
                .select_related("route", "boarding_stop", "destination_stop")
                .first()
            )
            if booking is None:
                return None, Response({"detail": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)

            if booking.status != "PENDING":
                return None, Response(
                    {"detail": f"Booking is {booking.status}, only PENDING bookings can be paid."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            payment = booking.payments.exclude(status="FAILED").first()
            if payment is None:
                payment = Payment.objects.create(
                    booking=booking,
                    amount_paise=booking.fare_paise,
                    payment_method=self.payment_method,
                )
            return payment, None

    def ensure_provider_payment(self, payment):
        if not payment.payment_reference:
            data = gateway.create_payment(payment.booking)
            payment.payment_reference = data["payment_reference"]
            payment.save(update_fields=["payment_reference", "updated_at"])

    def post(self, request, reference):
        payment, error = self.get_payable(request, reference)
        if error:
            return error
        if payment.payment_reference:
            return Response(PaymentSerializer(payment).data, status=status.HTTP_200_OK)
        try:
            self.ensure_provider_payment(payment)
        except PaymentAPIError as e:
            return self.provider_error(e)
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)

    def provider_error(self, e):
        if e.status_code is None:
            return Response({"detail": "Payment provider unavailable, try again."},
                            status=status.HTTP_503_SERVICE_UNAVAILABLE)
        if e.status_code == 400:
            return Response({"detail": "Payment request was rejected.", "provider": e.message},
                            status=status.HTTP_400_BAD_REQUEST)
        if e.status_code == 401:
            logger.error("Payment provider rejected the API key")
            return Response({"detail": "Payment service is misconfigured."},
                            status=status.HTTP_502_BAD_GATEWAY)
        if e.status_code == 404:
            return Response({"detail": "Payment not found at provider.", "provider": e.message},
                            status=status.HTTP_404_NOT_FOUND)
        if e.status_code == 409:
            return Response({"detail": "Payment conflict at provider.", "provider": e.message},
                            status=status.HTTP_409_CONFLICT)
        return Response({"detail": "Payment could not be processed.", "provider": e.message},
                        status=status.HTTP_502_BAD_GATEWAY)


class PayByUPIBookingView(PayBookingView):
    payment_method = "upi"

    def post(self, request, reference):
        payment, error = self.get_payable(request, reference)
        if error:
            return error
        if payment.transaction_id:
            return Response(PaymentTransactionSerializer(payment).data, status=status.HTTP_200_OK)

        try:
            self.ensure_provider_payment(payment)
            data = gateway.submit_transaction(payment.payment_reference, self.payment_method)
            payment.transaction_id = data["transaction_id"]
            payment.status = "PENDING"
            payment.save(update_fields=["transaction_id", "status", "updated_at"])
        except PaymentAPIError as e:
            return self.provider_error(e)

        return Response(PaymentTransactionSerializer(payment).data, status=status.HTTP_201_CREATED)


class PayBookingStatusView(APIView):
    def get(self, request, reference):
        booking = Booking.objects.filter(reference=reference, user=request.user).first()
        if booking is None:
            return Response({"detail": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)

        payment = booking.payments.order_by("-created_at").first()
        if payment is None:
            return Response({"detail": "No payment started for this booking."},
                            status=status.HTTP_404_NOT_FOUND)

        if payment.status == "PENDING" and payment.transaction_id:
            check_payment(payment.pk)
            payment.refresh_from_db()
            booking.refresh_from_db()

        return Response({
            "booking_status": booking.status,
            "payment": PaymentTransactionSerializer(payment).data,
        })
