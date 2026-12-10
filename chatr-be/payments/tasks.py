import logging

from celery import shared_task
from django.db import transaction
from django.utils import timezone

from bookings.models import Booking
from .models import Payment
from . import gateway
from .gateway import PaymentAPIError, STATUS_MAP

logger = logging.getLogger(__name__)


@shared_task
def check_pending_payments():
    # only payments that were submitted and are not finished yet
    ids = list(
        Payment.objects.filter(status="PENDING", transaction_id__isnull=False)
        .values_list("id", flat=True)
    )

    for payment_id in ids:
        try:
            check_payment(payment_id)
        except Exception:
            # one bad payment should not stop the rest
            logger.exception("Checking payment %s failed", payment_id)

    return len(ids)


def check_payment(payment_id):
    with transaction.atomic():
        # skip_locked: if another worker has this row, leave it to them
        payment = (
            Payment.objects.select_for_update(skip_locked=True)
            .filter(pk=payment_id, status="PENDING")
            .first()
        )
        if payment is None:
            return

        try:
            data = gateway.get_transaction(payment.transaction_id)
        except PaymentAPIError as e:
            logger.warning("Provider error for payment %s: %s", payment_id, e.message)
            return

        payment.last_checked_at = timezone.now()
        payment.check_count += 1

        new_status = STATUS_MAP.get(data.get("status"))
        if new_status is None:
            logger.warning("Unknown status %r for payment %s", data.get("status"), payment_id)
            new_status = "PENDING"

        payment.status = new_status
        payment.save(update_fields=["status", "last_checked_at", "check_count", "updated_at"])

        if new_status == "SUCCEEDED":
            Booking.objects.filter(pk=payment.booking_id).update(status="CONFIRMED", updated_at=timezone.now())
        elif new_status == "FAILED":
            Booking.objects.filter(pk=payment.booking_id).update(status="FAILED", updated_at=timezone.now())
