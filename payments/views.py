from django.db import connection, IntegrityError

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import PaymentSerializer


# =====================================================
# PAYMENTS
# GET ALL + CREATE
# =====================================================

class PaymentListCreateView(APIView):

    # GET /api/payments/
    def get(self, request):

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    payment_id,
                    order_id,
                    payment_method,
                    amount,
                    payment_status,
                    payment_date,
                    transaction_id
                FROM payments
                ORDER BY payment_date DESC
            """)

            columns = [
                column[0]
                for column in cursor.description
            ]

            payments = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        serializer = PaymentSerializer(
            payments,
            many=True
        )

        return Response(
            serializer.data
        )


    # POST /api/payments/
    def post(self, request):

        serializer = PaymentSerializer(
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

                # Check order exists
                cursor.execute(
                    """
                    SELECT
                        order_id,
                        total_amount
                    FROM orders
                    WHERE order_id = %s
                    """,
                    [data["order_id"]]
                )

                order = cursor.fetchone()

                if not order:

                    return Response(
                        {
                            "error": "Order not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                order_id = order[0]
                order_total = order[1]

                # Optional: verify payment amount
                if data["amount"] != order_total:

                    return Response(
                        {
                            "error": (
                                f"Payment amount must match "
                                f"order total ({order_total})."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )


                cursor.execute(
                    """
                    INSERT INTO payments
                    (
                        order_id,
                        payment_method,
                        amount,
                        payment_status,
                        transaction_id
                    )
                    VALUES (%s, %s, %s, %s, %s)

                    RETURNING
                        payment_id,
                        order_id,
                        payment_method,
                        amount,
                        payment_status,
                        payment_date,
                        transaction_id
                    """,
                    [
                        data["order_id"],
                        data["payment_method"],
                        data["amount"],
                        data.get(
                            "payment_status",
                            "pending"
                        ),
                        data.get("transaction_id"),
                    ]
                )

                row = cursor.fetchone()

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                payment = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": (
                        "Transaction ID already exists "
                        "or payment could not be created."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED
        )


# =====================================================
# SINGLE PAYMENT
# GET
# =====================================================

class PaymentDetailView(APIView):

    # GET /api/payments/<id>/
    def get(self, request, payment_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    payment_id,
                    order_id,
                    payment_method,
                    amount,
                    payment_status,
                    payment_date,
                    transaction_id
                FROM payments
                WHERE payment_id = %s
                """,
                [payment_id]
            )

            row = cursor.fetchone()

            if not row:

                return Response(
                    {
                        "error": "Payment not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            columns = [
                column[0]
                for column in cursor.description
            ]

            payment = dict(
                zip(columns, row)
            )

        return Response(
            PaymentSerializer(payment).data
        )