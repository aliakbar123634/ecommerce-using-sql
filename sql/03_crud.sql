-- =====================================================
-- PHASE 3: CRUD OPERATIONS
-- E-Commerce Management System
-- =====================================================


-- =====================================================
-- 1. ADD A NEW USER
-- =====================================================

INSERT INTO users
(
    name,
    email,
    password_hash,
    phone,
    address
)
VALUES
(
    'Ali CRUD User',
    'ali.crud@example.com',
    'test_hashed_password',
    '03001234567',
    'Bahawalpur, Pakistan'
);


-- =====================================================
-- 2. ADD A NEW PRODUCT
-- =====================================================

INSERT INTO products
(
    category_id,
    name,
    description,
    price,
    stock
)
VALUES
(
    1,
    'Premium Wireless Headphones',
    'High quality wireless headphones',
    149.99,
    50
);


-- =====================================================
-- 3. UPDATE PRODUCT PRICE
-- =====================================================

UPDATE products
SET price = 179.99,
    updated_at = CURRENT_TIMESTAMP
WHERE product_id = 1;


-- =====================================================
-- 4. UPDATE USER DETAILS
-- =====================================================

UPDATE users
SET
    name = 'Ali Updated',
    phone = '03111234567',
    address = 'Lahore, Pakistan',
    updated_at = CURRENT_TIMESTAMP
WHERE user_id = 1;


-- =====================================================
-- 5. DELETE A REVIEW
-- =====================================================

DELETE FROM reviews
WHERE review_id = 1;


-- =====================================================
-- 6. DISPLAY ALL PRODUCTS
-- =====================================================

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
ORDER BY product_id;


-- =====================================================
-- 7. DISPLAY ALL ORDERS OF A SPECIFIC CUSTOMER
-- =====================================================

SELECT
    order_id,
    user_id,
    order_date,
    status,
    total_amount,
    shipping_address
FROM orders
WHERE user_id = 1
ORDER BY order_date DESC;