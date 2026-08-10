from django.db import connection, IntegrityError

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import (
    OrderSerializer,
    OrderItemSerializer,
)


# =====================================================
# ORDERS
# GET ALL + CREATE
# =====================================================

class OrderListCreateView(APIView):

    # GET /api/orders/
    def get(self, request):

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    order_id,
                    user_id,
                    order_date,
                    status,
                    total_amount,
                    shipping_address
                FROM orders
                ORDER BY order_date DESC
            """)

            columns = [
                column[0]
                for column in cursor.description
            ]

            orders = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        serializer = OrderSerializer(
            orders,
            many=True
        )

        return Response(serializer.data)


    # POST /api/orders/
    def post(self, request):

        serializer = OrderSerializer(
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


                cursor.execute(
                    """
                    INSERT INTO orders
                    (
                        user_id,
                        status,
                        shipping_address
                    )
                    VALUES (%s, %s, %s)

                    RETURNING
                        order_id,
                        user_id,
                        order_date,
                        status,
                        total_amount,
                        shipping_address
                    """,
                    [
                        data["user_id"],
                        data.get(
                            "status",
                            "pending"
                        ),
                        data["shipping_address"],
                    ]
                )

                row = cursor.fetchone()

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                order = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": "Could not create order."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED
        )


# =====================================================
# SINGLE ORDER
# GET ORDER
# =====================================================

class OrderDetailView(APIView):

    # GET /api/orders/<id>/
    def get(self, request, order_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    order_id,
                    user_id,
                    order_date,
                    status,
                    total_amount,
                    shipping_address
                FROM orders
                WHERE order_id = %s
                """,
                [order_id]
            )

            row = cursor.fetchone()

            if not row:

                return Response(
                    {
                        "error": "Order not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            columns = [
                column[0]
                for column in cursor.description
            ]

            order = dict(
                zip(columns, row)
            )

        return Response(
            OrderSerializer(order).data
        )


# =====================================================
# USER ORDERS
# GET ALL ORDERS OF SPECIFIC USER
# =====================================================

class UserOrdersView(APIView):

    # GET /api/users/<id>/orders/
    def get(self, request, user_id):

        with connection.cursor() as cursor:

            # Check user
            cursor.execute(
                """
                SELECT user_id
                FROM users
                WHERE user_id = %s
                """,
                [user_id]
            )

            if not cursor.fetchone():

                return Response(
                    {
                        "error": "User not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )


            cursor.execute(
                """
                SELECT
                    order_id,
                    user_id,
                    order_date,
                    status,
                    total_amount,
                    shipping_address
                FROM orders
                WHERE user_id = %s
                ORDER BY order_date DESC
                """,
                [user_id]
            )

            columns = [
                column[0]
                for column in cursor.description
            ]

            orders = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        return Response(
            OrderSerializer(
                orders,
                many=True
            ).data
        )


# =====================================================
# ORDER ITEMS
# GET ITEMS OF ORDER
# =====================================================

class OrderItemListCreateView(APIView):

    # GET /api/orders/<id>/items/
    def get(self, request, order_id):

        with connection.cursor() as cursor:

            # Check order
            cursor.execute(
                """
                SELECT order_id
                FROM orders
                WHERE order_id = %s
                """,
                [order_id]
            )

            if not cursor.fetchone():

                return Response(
                    {
                        "error": "Order not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )


            cursor.execute(
                """
                SELECT
                    order_item_id,
                    order_id,
                    product_id,
                    quantity,
                    unit_price
                FROM order_items
                WHERE order_id = %s
                ORDER BY order_item_id
                """,
                [order_id]
            )

            columns = [
                column[0]
                for column in cursor.description
            ]

            items = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        return Response(
            OrderItemSerializer(
                items,
                many=True
            ).data
        )


    # POST /api/orders/<id>/items/
    def post(self, request, order_id):

        serializer = OrderItemSerializer(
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

                # Check order
                cursor.execute(
                    """
                    SELECT order_id
                    FROM orders
                    WHERE order_id = %s
                    """,
                    [order_id]
                )

                if not cursor.fetchone():

                    return Response(
                        {
                            "error": "Order not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )


                # Get product price
                cursor.execute(
                    """
                    SELECT price
                    FROM products
                    WHERE product_id = %s
                    """,
                    [data["product_id"]]
                )

                product = cursor.fetchone()

                if not product:

                    return Response(
                        {
                            "error": "Product not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                unit_price = product[0]


                # Insert order item
                cursor.execute(
                    """
                    INSERT INTO order_items
                    (
                        order_id,
                        product_id,
                        quantity,
                        unit_price
                    )
                    VALUES (%s, %s, %s, %s)

                    RETURNING
                        order_item_id,
                        order_id,
                        product_id,
                        quantity,
                        unit_price
                    """,
                    [
                        order_id,
                        data["product_id"],
                        data["quantity"],
                        unit_price,
                    ]
                )

                row = cursor.fetchone()

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                item = dict(
                    zip(columns, row)
                )


                # Update order total
                cursor.execute(
                    """
                    UPDATE orders
                    SET total_amount = (
                        SELECT COALESCE(
                            SUM(quantity * unit_price),
                            0
                        )
                        FROM order_items
                        WHERE order_id = %s
                    )
                    WHERE order_id = %s
                    """,
                    [
                        order_id,
                        order_id
                    ]
                )

        except IntegrityError:

            return Response(
                {
                    "error": (
                        "This product already exists "
                        "in this order."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            OrderItemSerializer(item).data,
            status=status.HTTP_201_CREATED
        )


# =====================================================
# DELETE ORDER ITEM
# =====================================================

class OrderItemDetailView(APIView):

    # DELETE /api/order-items/<id>/
    def delete(self, request, order_item_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    order_id
                FROM order_items
                WHERE order_item_id = %s
                """,
                [order_item_id]
            )

            item = cursor.fetchone()

            if not item:

                return Response(
                    {
                        "error": "Order item not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            order_id = item[0]


            cursor.execute(
                """
                DELETE FROM order_items
                WHERE order_item_id = %s
                """,
                [order_item_id]
            )


            # Recalculate order total
            cursor.execute(
                """
                UPDATE orders
                SET total_amount = (
                    SELECT COALESCE(
                        SUM(quantity * unit_price),
                        0
                    )
                    FROM order_items
                    WHERE order_id = %s
                )
                WHERE order_id = %s
                """,
                [
                    order_id,
                    order_id
                ]
            )

        return Response(
            {
                "message": "Order item deleted successfully."
            },
            status=status.HTTP_200_OK
        )