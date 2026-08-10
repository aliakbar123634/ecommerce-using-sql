from rest_framework import serializers


class PaymentSerializer(serializers.Serializer):
    payment_id = serializers.IntegerField(read_only=True)

    order_id = serializers.IntegerField()

    payment_method = serializers.ChoiceField(
        choices=[
            "cash",
            "card",
            "bank_transfer",
            "easypaisa",
            "jazzcash",
        ]
    )

    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0
    )

    payment_status = serializers.ChoiceField(
        choices=[
            "pending",
            "completed",
            "failed",
            "refunded",
        ],
        required=False
    )

    payment_date = serializers.DateTimeField(
        read_only=True
    )

    transaction_id = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
        allow_null=True
    )