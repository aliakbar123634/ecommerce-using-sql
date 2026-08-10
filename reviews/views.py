from django.db import connection, IntegrityError

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import ReviewSerializer


# =====================================================
# REVIEWS
# GET ALL + CREATE
# =====================================================

class ReviewListCreateView(APIView):

    # GET /api/reviews/
    def get(self, request):

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    review_id,
                    user_id,
                    product_id,
                    rating,
                    comment,
                    created_at
                FROM reviews
                ORDER BY created_at DESC
            """)

            columns = [
                column[0]
                for column in cursor.description
            ]

            reviews = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        serializer = ReviewSerializer(
            reviews,
            many=True
        )

        return Response(
            serializer.data
        )


    # POST /api/reviews/
    def post(self, request):

        serializer = ReviewSerializer(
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

                # Check user exists
                cursor.execute(
                    """
                    SELECT user_id
                    FROM users
                    WHERE user_id = %s
                    """,
                    [data["user_id"]]
                )

                if not cursor.fetchone():

                    return Response(
                        {
                            "error": "User not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )


                # Check product exists
                cursor.execute(
                    """
                    SELECT product_id
                    FROM products
                    WHERE product_id = %s
                    """,
                    [data["product_id"]]
                )

                if not cursor.fetchone():

                    return Response(
                        {
                            "error": "Product not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )


                # Insert review
                cursor.execute(
                    """
                    INSERT INTO reviews
                    (
                        user_id,
                        product_id,
                        rating,
                        comment
                    )
                    VALUES (%s, %s, %s, %s)

                    RETURNING
                        review_id,
                        user_id,
                        product_id,
                        rating,
                        comment,
                        created_at
                    """,
                    [
                        data["user_id"],
                        data["product_id"],
                        data["rating"],
                        data.get("comment"),
                    ]
                )

                row = cursor.fetchone()

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                review = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": (
                        "This user has already "
                        "reviewed this product."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            ReviewSerializer(review).data,
            status=status.HTTP_201_CREATED
        )


# =====================================================
# SINGLE REVIEW
# GET + PUT + DELETE
# =====================================================

class ReviewDetailView(APIView):

    # GET /api/reviews/<id>/
    def get(self, request, review_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    review_id,
                    user_id,
                    product_id,
                    rating,
                    comment,
                    created_at
                FROM reviews
                WHERE review_id = %s
                """,
                [review_id]
            )

            row = cursor.fetchone()

            if not row:

                return Response(
                    {
                        "error": "Review not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            columns = [
                column[0]
                for column in cursor.description
            ]

            review = dict(
                zip(columns, row)
            )

        return Response(
            ReviewSerializer(review).data
        )


    # PUT /api/reviews/<id>/
    def put(self, request, review_id):

        serializer = ReviewSerializer(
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

                # Check user
                cursor.execute(
                    """
                    SELECT user_id
                    FROM users
                    WHERE user_id = %s
                    """,
                    [data["user_id"]]
                )

                if not cursor.fetchone():

                    return Response(
                        {
                            "error": "User not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )


                # Check product
                cursor.execute(
                    """
                    SELECT product_id
                    FROM products
                    WHERE product_id = %s
                    """,
                    [data["product_id"]]
                )

                if not cursor.fetchone():

                    return Response(
                        {
                            "error": "Product not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )


                # Update review
                cursor.execute(
                    """
                    UPDATE reviews
                    SET
                        user_id = %s,
                        product_id = %s,
                        rating = %s,
                        comment = %s
                    WHERE review_id = %s

                    RETURNING
                        review_id,
                        user_id,
                        product_id,
                        rating,
                        comment,
                        created_at
                    """,
                    [
                        data["user_id"],
                        data["product_id"],
                        data["rating"],
                        data.get("comment"),
                        review_id,
                    ]
                )

                row = cursor.fetchone()

                if not row:

                    return Response(
                        {
                            "error": "Review not found."
                        },
                        status=status.HTTP_404_NOT_FOUND
                    )

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                review = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": (
                        "This user has already "
                        "reviewed this product."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            ReviewSerializer(review).data
        )


    # DELETE /api/reviews/<id>/
    def delete(self, request, review_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                DELETE FROM reviews
                WHERE review_id = %s
                RETURNING review_id
                """,
                [review_id]
            )

            deleted_review = cursor.fetchone()

            if not deleted_review:

                return Response(
                    {
                        "error": "Review not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )