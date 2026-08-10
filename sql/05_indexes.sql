-- =====================================================
-- PHASE 5: INDEXING
-- E-Commerce Management System
-- PostgreSQL
-- =====================================================


-- =====================================================
-- 1. USER EMAIL INDEX
-- =====================================================

-- Before index
EXPLAIN ANALYZE
SELECT
    user_id,
    name,
    email
FROM users
WHERE email = 'test@example.com';


-- Create index
CREATE INDEX IF NOT EXISTS idx_users_email
ON users(email);


-- After index
EXPLAIN ANALYZE
SELECT
    user_id,
    name,
    email
FROM users
WHERE email = 'test@example.com';



-- =====================================================
-- 2. PRODUCT NAME INDEX
-- =====================================================

-- Before index
EXPLAIN ANALYZE
SELECT
    product_id,
    name,
    price
FROM products
WHERE name = 'Wireless Headphones';


-- Create index
CREATE INDEX IF NOT EXISTS idx_products_name
ON products(name);


-- After index
EXPLAIN ANALYZE
SELECT
    product_id,
    name,
    price
FROM products
WHERE name = 'Wireless Headphones';



-- =====================================================
-- 3. ORDER DATE INDEX
-- =====================================================

-- Before index
EXPLAIN ANALYZE
SELECT
    order_id,
    user_id,
    order_date,
    total_amount
FROM orders
WHERE order_date >= CURRENT_DATE - INTERVAL '30 days';


-- Create index
CREATE INDEX IF NOT EXISTS idx_orders_order_date
ON orders(order_date);


-- After index
EXPLAIN ANALYZE
SELECT
    order_id,
    user_id,
    order_date,
    total_amount
FROM orders
WHERE order_date >= CURRENT_DATE - INTERVAL '30 days';