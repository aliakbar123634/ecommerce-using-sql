from rest_framework import serializers


class OrderSerializer(serializers.Serializer):
    order_id = serializers.IntegerField(read_only=True)

    user_id = serializers.IntegerField()

    order_date = serializers.DateTimeField(read_only=True)

    status = serializers.ChoiceField(
        choices=[
            "pending",
            "confirmed",
            "shipped",
            "delivered",
            "cancelled",
        ],
        required=False
    )

    total_amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    shipping_address = serializers.CharField()


class OrderItemSerializer(serializers.Serializer):
    order_item_id = serializers.IntegerField(read_only=True)

    order_id = serializers.IntegerField(
        read_only=True
    )

    product_id = serializers.IntegerField()

    quantity = serializers.IntegerField(
        min_value=1
    )

    unit_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )