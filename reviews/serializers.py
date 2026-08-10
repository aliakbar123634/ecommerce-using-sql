from rest_framework import serializers


class ReviewSerializer(serializers.Serializer):
    review_id = serializers.IntegerField(read_only=True)

    user_id = serializers.IntegerField()

    product_id = serializers.IntegerField()

    rating = serializers.IntegerField(
        min_value=1,
        max_value=5
    )

    comment = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True
    )

    created_at = serializers.DateTimeField(
        read_only=True
    )