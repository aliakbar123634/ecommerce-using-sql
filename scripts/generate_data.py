import os
import sys
import random
from decimal import Decimal
from faker import Faker
from datetime import datetime, timedelta

# Project root ko Python path mein add karo
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

# Django settings
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from django.db import connection, transaction
from django.contrib.auth.hashers import make_password


fake = Faker()

# -----------------------------
# Configuration
# -----------------------------

CATEGORY_COUNT = 10
USER_COUNT = 100
PRODUCT_COUNT = 200
ORDER_COUNT = 500
ORDER_ITEM_COUNT = 1000
PAYMENT_COUNT = 500
REVIEW_COUNT = 300


# -----------------------------
# Sample data
# -----------------------------

CATEGORY_NAMES = [
    "Electronics",
    "Clothing",
    "Books",
    "Sports",
    "Beauty",
    "Home",
    "Gaming",
    "Shoes",
    "Accessories",
    "Groceries",
]

PRODUCT_NAMES = [
    "Wireless Headphones",
    "Smart Watch",
    "Gaming Mouse",
    "Mechanical Keyboard",
    "Bluetooth Speaker",
    "Running Shoes",
    "Leather Wallet",
    "Backpack",
    "Power Bank",
    "USB Cable",
    "Smartphone",
    "Laptop Stand",
    "Webcam",
    "Fitness Tracker",
    "Desk Lamp",
    "Coffee Maker",
    "Water Bottle",
    "Sunglasses",
    "T-Shirt",
    "Hoodie",
]


# -----------------------------
# Generate Categories
# -----------------------------

def generate_categories():
    categories = []

    for name in CATEGORY_NAMES:
        categories.append(
            (
                name,
                fake.text(max_nb_chars=100),
            )
        )

    with connection.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO categories (name, description)
            VALUES (%s, %s)
            """,
            categories,
        )

        cursor.execute(
            """
            SELECT category_id
            FROM categories
            ORDER BY category_id
            """
        )

        category_ids = [row[0] for row in cursor.fetchall()]

    print(f"Categories inserted: {len(category_ids)}")

    return category_ids


# -----------------------------
# Generate Users
# -----------------------------

def generate_users():
    users = []

    password_hash = make_password("Test@123")

    for _ in range(USER_COUNT):
        name = fake.name()
        email = fake.unique.email()
        phone = fake.numerify("+92-3#########")
        address = fake.address()

        users.append(
            (
                name,
                email,
                password_hash,
                phone,
                address,
            )
        )

    with connection.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO users
            (name, email, password_hash, phone, address)
            VALUES (%s, %s, %s, %s, %s)
            """,
            users,
        )

        cursor.execute(
            """
            SELECT user_id
            FROM users
            ORDER BY user_id
            """
        )

        user_ids = [row[0] for row in cursor.fetchall()]

    print(f"Users inserted: {len(user_ids)}")

    return user_ids


# -----------------------------
# Generate Products
# -----------------------------

def generate_products(category_ids):
    products = []

    for i in range(PRODUCT_COUNT):
        base_name = PRODUCT_NAMES[i % len(PRODUCT_NAMES)]

        name = f"{base_name} {i + 1}"

        description = fake.text(max_nb_chars=200)

        price = Decimal(
            str(round(random.uniform(10, 1000), 2))
        )

        stock = random.randint(0, 100)

        category_id = random.choice(category_ids)

        products.append(
            (
                category_id,
                name,
                description,
                price,
                stock,
            )
        )

    with connection.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO products
            (category_id, name, description, price, stock)
            VALUES (%s, %s, %s, %s, %s)
            """,
            products,
        )

        cursor.execute(
            """
            SELECT product_id
            FROM products
            ORDER BY product_id
            """
        )

        product_ids = [row[0] for row in cursor.fetchall()]

    print(f"Products inserted: {len(product_ids)}")

    return product_ids


# -----------------------------
# Generate Orders
# -----------------------------

def generate_orders(user_ids):
    orders = []

    for _ in range(ORDER_COUNT):
        user_id = random.choice(user_ids)

        order_date = fake.date_time_between(
            start_date=datetime.now() - timedelta(days=365),
            end_date=datetime.now()
        )

        status = random.choice(
            [
                "pending",
                "confirmed",
                "shipped",
                "delivered",
                "cancelled",
            ]
        )

        orders.append(
            (
                user_id,
                order_date,
                status,
                Decimal("0.00"),
                fake.address(),
            )
        )

    order_ids = []

    with connection.cursor() as cursor:
        for order in orders:
            cursor.execute(
                """
                INSERT INTO orders
                (user_id, order_date, status, total_amount, shipping_address)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING order_id
                """,
                order,
            )

            order_ids.append(cursor.fetchone()[0])

    print(f"Orders inserted: {len(order_ids)}")

    return order_ids


# -----------------------------
# Generate Order Items
# Exactly 1000 items
# 2 products per order
# -----------------------------

def generate_order_items(order_ids, product_ids):
    order_items = []

    for order_id in order_ids:

        # Select two different products
        selected_products = random.sample(product_ids, 2)

        for product_id in selected_products:

            quantity = random.randint(1, 5)

            # Get current product price
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT price
                    FROM products
                    WHERE product_id = %s
                    """,
                    [product_id],
                )

                unit_price = cursor.fetchone()[0]

            order_items.append(
                (
                    order_id,
                    product_id,
                    quantity,
                    unit_price,
                )
            )

    with connection.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO order_items
            (order_id, product_id, quantity, unit_price)
            VALUES (%s, %s, %s, %s)
            """,
            order_items,
        )

    print(f"Order Items inserted: {len(order_items)}")


# -----------------------------
# Calculate Order Totals
# -----------------------------

def update_order_totals():
    with connection.cursor() as cursor:

        cursor.execute(
            """
            UPDATE orders o
            SET total_amount = sub.total
            FROM (
                SELECT
                    order_id,
                    SUM(quantity * unit_price) AS total
                FROM order_items
                GROUP BY order_id
            ) AS sub
            WHERE o.order_id = sub.order_id
            """
        )

    print("Order totals updated")


# -----------------------------
# Generate Payments
# Exactly 500
# One payment per order
# -----------------------------

def generate_payments(order_ids):
    payments = []

    for order_id in order_ids:

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT total_amount
                FROM orders
                WHERE order_id = %s
                """,
                [order_id],
            )

            amount = cursor.fetchone()[0]

        payment_method = random.choice(
            [
                "cash",
                "card",
                "bank_transfer",
                "easypaisa",
                "jazzcash",
            ]
        )

        payment_status = random.choice(
            [
                "completed",
                "completed",
                "completed",
                "pending",
                "failed",
            ]
        )

        transaction_id = fake.unique.bothify(
            text="TXN-##########"
        )

        payments.append(
            (
                order_id,
                payment_method,
                amount,
                payment_status,
                transaction_id,
            )
        )

    with connection.cursor() as cursor:
        cursor.executemany(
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
            """,
            payments,
        )

    print(f"Payments inserted: {len(payments)}")


# -----------------------------
# Generate Reviews
# Exactly 300 unique
# user + product combinations
# -----------------------------

def generate_reviews(user_ids, product_ids):
    reviews = []
    combinations = set()

    while len(reviews) < REVIEW_COUNT:

        user_id = random.choice(user_ids)
        product_id = random.choice(product_ids)

        combination = (user_id, product_id)

        if combination in combinations:
            continue

        combinations.add(combination)

        rating = random.randint(1, 5)

        comment = fake.text(max_nb_chars=150)

        reviews.append(
            (
                user_id,
                product_id,
                rating,
                comment,
            )
        )

    with connection.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO reviews
            (user_id, product_id, rating, comment)
            VALUES (%s, %s, %s, %s)
            """,
            reviews,
        )

    print(f"Reviews inserted: {len(reviews)}")


# -----------------------------
# Main
# -----------------------------

def main():

    print("\nStarting database seeding...\n")

    with transaction.atomic():

        category_ids = generate_categories()

        user_ids = generate_users()

        product_ids = generate_products(category_ids)

        order_ids = generate_orders(user_ids)

        generate_order_items(
            order_ids,
            product_ids
        )

        update_order_totals()

        generate_payments(order_ids)

        generate_reviews(
            user_ids,
            product_ids
        )

    print("\n--------------------------------")
    print("DATABASE SEEDING COMPLETED")
    print("--------------------------------")
    print("Categories :", CATEGORY_COUNT)
    print("Users      :", USER_COUNT)
    print("Products   :", PRODUCT_COUNT)
    print("Orders     :", ORDER_COUNT)
    print("OrderItems :", ORDER_ITEM_COUNT)
    print("Payments   :", PAYMENT_COUNT)
    print("Reviews    :", REVIEW_COUNT)
    print("--------------------------------")


if __name__ == "__main__":
    main()