import requests
from django.conf import settings

TIMEOUT = 10

def payment_call(method, path, payload=None):
    url = settings.PAYMENT_API_BASE_URL.rstrip("/") + path
    headers = {"X-API-Key": settings.PAYMENT_API_KEY}

    try:
        res = requests.request(method, url, json=payload, headers=headers, timeout=TIMEOUT)
    except requests.RequestException:
        raise PaymentAPIError("Payment provider is not reachable", None)

    if res.status_code >= 400:
        try:
            detail = res.json()
        except ValueError:
            detail = res.text
        raise PaymentAPIError(detail, res.status_code)

    return res.json()


def create_payment(booking):
    return payment_call("POST", "/v1/payments", {
        "booking_id": str(booking.reference),
        "route_code": booking.route.name,
        "boarding_stop_code": booking.boarding_stop.code,
        "destination_stop_code": booking.destination_stop.code,
        "amount_paise": booking.fare_paise,
    })


def submit_transaction(payment_reference, payment_method="upi"):
    return payment_call("POST", f"/v1/payments/{payment_reference}/transactions", {
        "payment_method": payment_method,
    })


def get_transaction(transaction_id):
    return payment_call("GET", f"/v1/transactions/{transaction_id}")

STATUS_MAP = {
    "pending": "PENDING",
    "succeeded": "SUCCEEDED",
    "failed": "FAILED",
}

class PaymentAPIError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code