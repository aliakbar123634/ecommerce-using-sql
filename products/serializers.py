from rest_framework import serializers


class CategorySerializer(serializers.Serializer):
    category_id = serializers.IntegerField(read_only=True)

    name = serializers.CharField(
        max_length=100
    )

    description = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True
    )

    created_at = serializers.DateTimeField(
        read_only=True
    )


class ProductSerializer(serializers.Serializer):
    product_id = serializers.IntegerField(read_only=True)

    category_id = serializers.IntegerField()

    name = serializers.CharField(
        max_length=200
    )

    description = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True
    )

    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0
    )

    stock = serializers.IntegerField(
        min_value=0
    )

    created_at = serializers.DateTimeField(
        read_only=True
    )

    updated_at = serializers.DateTimeField(
        read_only=True
    )