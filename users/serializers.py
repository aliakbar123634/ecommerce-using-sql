from rest_framework import serializers


class UserSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(read_only=True)

    name = serializers.CharField(
        max_length=100
    )

    email = serializers.EmailField()

    password_hash = serializers.CharField(
        max_length=255,
        write_only=True,
        required=False
    )

    phone = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
        allow_null=True
    )

    address = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True
    )

    created_at = serializers.DateTimeField(
        read_only=True
    )

    updated_at = serializers.DateTimeField(
        read_only=True
    )