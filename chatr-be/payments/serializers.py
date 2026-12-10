from rest_framework import serializers

from .models import Payment

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["payment_reference", "payment_method", "amount_paise", "status", "created_at"]


class PaymentTransactionSerializer(PaymentSerializer):
    class Meta(PaymentSerializer.Meta):
        fields = ["payment_reference", "transaction_id", "payment_method", "amount_paise", "status", "created_at"]
