from django.db import connection, IntegrityError

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import UserSerializer


# -------------------------------------------------
# GET ALL USERS
# POST NEW USER
# -------------------------------------------------

class UserListCreateView(APIView):

    # GET /api/users/
    def get(self, request):

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    user_id,
                    name,
                    email,
                    phone,
                    address,
                    created_at,
                    updated_at
                FROM users
                ORDER BY user_id DESC
            """)

            columns = [
                column[0]
                for column in cursor.description
            ]

            users = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        serializer = UserSerializer(
            users,
            many=True
        )

        return Response(serializer.data)


    # POST /api/users/
    def post(self, request):

        serializer = UserSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data

        # password required for new user
        if not data.get("password_hash"):
            return Response(
                {
                    "password_hash": [
                        "This field is required."
                    ]
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    INSERT INTO users
                    (
                        name,
                        email,
                        password_hash,
                        phone,
                        address
                    )
                    VALUES (%s, %s, %s, %s, %s)

                    RETURNING
                        user_id,
                        name,
                        email,
                        phone,
                        address,
                        created_at,
                        updated_at
                    """,
                    [
                        data["name"],
                        data["email"],
                        data["password_hash"],
                        data.get("phone"),
                        data.get("address"),
                    ]
                )

                row = cursor.fetchone()

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                user = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": "Email already exists."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            UserSerializer(user).data,
            status=status.HTTP_201_CREATED
        )


# -------------------------------------------------
# GET SINGLE USER
# PUT USER
# PATCH USER
# DELETE USER
# -------------------------------------------------

class UserDetailView(APIView):

    # GET /api/users/<id>/
    def get(self, request, user_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    user_id,
                    name,
                    email,
                    phone,
                    address,
                    created_at,
                    updated_at
                FROM users
                WHERE user_id = %s
                """,
                [user_id]
            )

            row = cursor.fetchone()

            if not row:
                return Response(
                    {
                        "error": "User not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            columns = [
                column[0]
                for column in cursor.description
            ]

            user = dict(
                zip(columns, row)
            )

        return Response(
            UserSerializer(user).data
        )


    # PUT /api/users/<id>/
    def put(self, request, user_id):

        serializer = UserSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data

        try:

            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    UPDATE users
                    SET
                        name = %s,
                        email = %s,
                        phone = %s,
                        address = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = %s

                    RETURNING
                        user_id,
                        name,
                        email,
                        phone,
                        address,
                        created_at,
                        updated_at
                    """,
                    [
                        data["name"],
                        data["email"],
                        data.get("phone"),
                        data.get("address"),
                        user_id,
                    ]
                )

                row = cursor.fetchone()

                if not row:
                    return Response(
                        {
                            "error": "User not found."
                        },
                        status=status.HTTP_404_NOT_FOUND
                    )

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                user = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": "Email already exists."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            UserSerializer(user).data
        )


    # PATCH /api/users/<id>/
    def patch(self, request, user_id):

        # First get existing user
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    user_id,
                    name,
                    email,
                    phone,
                    address,
                    created_at,
                    updated_at
                FROM users
                WHERE user_id = %s
                """,
                [user_id]
            )

            row = cursor.fetchone()

            if not row:
                return Response(
                    {
                        "error": "User not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            columns = [
                column[0]
                for column in cursor.description
            ]

            existing_user = dict(
                zip(columns, row)
            )


        # Merge old + new data
        updated_data = {
            "name": existing_user["name"],
            "email": existing_user["email"],
            "phone": existing_user["phone"],
            "address": existing_user["address"],
        }

        updated_data.update(request.data)

        serializer = UserSerializer(
            data=updated_data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data

        try:

            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    UPDATE users
                    SET
                        name = %s,
                        email = %s,
                        phone = %s,
                        address = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = %s

                    RETURNING
                        user_id,
                        name,
                        email,
                        phone,
                        address,
                        created_at,
                        updated_at
                    """,
                    [
                        data["name"],
                        data["email"],
                        data.get("phone"),
                        data.get("address"),
                        user_id,
                    ]
                )

                row = cursor.fetchone()

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                user = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": "Email already exists."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            UserSerializer(user).data
        )


    # DELETE /api/users/<id>/
    def delete(self, request, user_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                DELETE FROM users
                WHERE user_id = %s
                RETURNING user_id
                """,
                [user_id]
            )

            deleted_user = cursor.fetchone()

            if not deleted_user:
                return Response(
                    {
                        "error": "User not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

        return Response(
            {
                "message": "User deleted successfully."
            },
            status=status.HTTP_204_NO_CONTENT
        )