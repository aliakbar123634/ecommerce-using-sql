from django.db import connection, IntegrityError

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import CategorySerializer , ProductSerializer


# =================================================
# CATEGORY LIST + CREATE
# =================================================

class CategoryListCreateView(APIView):

    # GET /api/categories/
    def get(self, request):

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    category_id,
                    name,
                    description,
                    created_at
                FROM categories
                ORDER BY category_id
            """)

            columns = [
                column[0]
                for column in cursor.description
            ]

            categories = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        serializer = CategorySerializer(
            categories,
            many=True
        )

        return Response(
            serializer.data
        )


    # POST /api/categories/
    def post(self, request):

        serializer = CategorySerializer(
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
                    INSERT INTO categories
                    (
                        name,
                        description
                    )
                    VALUES (%s, %s)

                    RETURNING
                        category_id,
                        name,
                        description,
                        created_at
                    """,
                    [
                        data["name"],
                        data.get("description"),
                    ]
                )

                row = cursor.fetchone()

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                category = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": "Category name already exists."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            CategorySerializer(category).data,
            status=status.HTTP_201_CREATED
        )


# =================================================
# CATEGORY DETAIL
# GET + DELETE
# =================================================

class CategoryDetailView(APIView):

    # GET /api/categories/<id>/
    def get(self, request, category_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    category_id,
                    name,
                    description,
                    created_at
                FROM categories
                WHERE category_id = %s
                """,
                [category_id]
            )

            row = cursor.fetchone()

            if not row:

                return Response(
                    {
                        "error": "Category not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            columns = [
                column[0]
                for column in cursor.description
            ]

            category = dict(
                zip(columns, row)
            )

        return Response(
            CategorySerializer(category).data
        )


    # DELETE /api/categories/<id>/
    def delete(self, request, category_id):

        try:

            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    DELETE FROM categories
                    WHERE category_id = %s

                    RETURNING category_id
                    """,
                    [category_id]
                )

                deleted_category = cursor.fetchone()

                if not deleted_category:

                    return Response(
                        {
                            "error": "Category not found."
                        },
                        status=status.HTTP_404_NOT_FOUND
                    )

        except IntegrityError:

            return Response(
                {
                    "error": (
                        "Cannot delete this category because "
                        "products are using it."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


# =================================================
# PRODUCT LIST + CREATE
# =================================================

class ProductListCreateView(APIView):

    # GET /api/products/
    def get(self, request):

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    product_id,
                    category_id,
                    name,
                    description,
                    price,
                    stock,
                    created_at,
                    updated_at
                FROM products
                ORDER BY product_id DESC
            """)

            columns = [
                column[0]
                for column in cursor.description
            ]

            products = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        serializer = ProductSerializer(
            products,
            many=True
        )

        return Response(
            serializer.data
        )


    # POST /api/products/
    def post(self, request):

        serializer = ProductSerializer(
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

                # Check category exists
                cursor.execute(
                    """
                    SELECT category_id
                    FROM categories
                    WHERE category_id = %s
                    """,
                    [data["category_id"]]
                )

                if not cursor.fetchone():
                    return Response(
                        {
                            "error": "Category not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                cursor.execute(
                    """
                    INSERT INTO products
                    (
                        category_id,
                        name,
                        description,
                        price,
                        stock
                    )
                    VALUES (%s, %s, %s, %s, %s)

                    RETURNING
                        product_id,
                        category_id,
                        name,
                        description,
                        price,
                        stock,
                        created_at,
                        updated_at
                    """,
                    [
                        data["category_id"],
                        data["name"],
                        data.get("description"),
                        data["price"],
                        data["stock"],
                    ]
                )

                row = cursor.fetchone()

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                product = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": "Could not create product."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            ProductSerializer(product).data,
            status=status.HTTP_201_CREATED
        )


# =================================================
# PRODUCT DETAIL
# GET + PUT + PATCH + DELETE
# =================================================

class ProductDetailView(APIView):

    # GET /api/products/<id>/
    def get(self, request, product_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    product_id,
                    category_id,
                    name,
                    description,
                    price,
                    stock,
                    created_at,
                    updated_at
                FROM products
                WHERE product_id = %s
                """,
                [product_id]
            )

            row = cursor.fetchone()

            if not row:

                return Response(
                    {
                        "error": "Product not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            columns = [
                column[0]
                for column in cursor.description
            ]

            product = dict(
                zip(columns, row)
            )

        return Response(
            ProductSerializer(product).data
        )


    # PUT /api/products/<id>/
    def put(self, request, product_id):

        serializer = ProductSerializer(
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

                # Check category
                cursor.execute(
                    """
                    SELECT category_id
                    FROM categories
                    WHERE category_id = %s
                    """,
                    [data["category_id"]]
                )

                if not cursor.fetchone():
                    return Response(
                        {
                            "error": "Category not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                cursor.execute(
                    """
                    UPDATE products
                    SET
                        category_id = %s,
                        name = %s,
                        description = %s,
                        price = %s,
                        stock = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE product_id = %s

                    RETURNING
                        product_id,
                        category_id,
                        name,
                        description,
                        price,
                        stock,
                        created_at,
                        updated_at
                    """,
                    [
                        data["category_id"],
                        data["name"],
                        data.get("description"),
                        data["price"],
                        data["stock"],
                        product_id,
                    ]
                )

                row = cursor.fetchone()

                if not row:

                    return Response(
                        {
                            "error": "Product not found."
                        },
                        status=status.HTTP_404_NOT_FOUND
                    )

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                product = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": "Could not update product."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            ProductSerializer(product).data
        )


    # PATCH /api/products/<id>/
    def patch(self, request, product_id):

        # Get existing product
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    product_id,
                    category_id,
                    name,
                    description,
                    price,
                    stock,
                    created_at,
                    updated_at
                FROM products
                WHERE product_id = %s
                """,
                [product_id]
            )

            row = cursor.fetchone()

            if not row:

                return Response(
                    {
                        "error": "Product not found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            columns = [
                column[0]
                for column in cursor.description
            ]

            existing_product = dict(
                zip(columns, row)
            )


        # Existing + new values
        updated_data = {
            "category_id": existing_product["category_id"],
            "name": existing_product["name"],
            "description": existing_product["description"],
            "price": existing_product["price"],
            "stock": existing_product["stock"],
        }

        updated_data.update(request.data)

        serializer = ProductSerializer(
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

                # Check category
                cursor.execute(
                    """
                    SELECT category_id
                    FROM categories
                    WHERE category_id = %s
                    """,
                    [data["category_id"]]
                )

                if not cursor.fetchone():

                    return Response(
                        {
                            "error": "Category not found."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                cursor.execute(
                    """
                    UPDATE products
                    SET
                        category_id = %s,
                        name = %s,
                        description = %s,
                        price = %s,
                        stock = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE product_id = %s

                    RETURNING
                        product_id,
                        category_id,
                        name,
                        description,
                        price,
                        stock,
                        created_at,
                        updated_at
                    """,
                    [
                        data["category_id"],
                        data["name"],
                        data.get("description"),
                        data["price"],
                        data["stock"],
                        product_id,
                    ]
                )

                row = cursor.fetchone()

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                product = dict(
                    zip(columns, row)
                )

        except IntegrityError:

            return Response(
                {
                    "error": "Could not update product."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            ProductSerializer(product).data
        )


    # DELETE /api/products/<id>/
    def delete(self, request, product_id):

        try:

            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    DELETE FROM products
                    WHERE product_id = %s
                    RETURNING product_id
                    """,
                    [product_id]
                )

                deleted_product = cursor.fetchone()

                if not deleted_product:

                    return Response(
                        {
                            "error": "Product not found."
                        },
                        status=status.HTTP_404_NOT_FOUND
                    )

        except IntegrityError:

            return Response(
                {
                    "error": (
                        "Cannot delete this product because "
                        "it is used in orders or reviews."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )