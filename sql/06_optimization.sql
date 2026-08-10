-- =====================================================
-- PHASE 6: PERFORMANCE OPTIMIZATION
-- E-Commerce Management System
-- PostgreSQL
-- =====================================================


-- =====================================================
-- QUERY 1
-- CUSTOMER ORDER HISTORY
-- =====================================================


-- -----------------------------------------------------
-- BEFORE OPTIMIZATION
-- Inefficient:
-- 1. SELECT *
-- 2. No dedicated composite index
-- -----------------------------------------------------

EXPLAIN ANALYZE
SELECT *
FROM orders
WHERE user_id = 1
ORDER BY order_date DESC;


-- -----------------------------------------------------
-- CREATE APPROPRIATE INDEX
-- -----------------------------------------------------

CREATE INDEX IF NOT EXISTS idx_orders_user_date
ON orders(user_id, order_date DESC);


-- -----------------------------------------------------
-- AFTER OPTIMIZATION
-- Avoid SELECT *
-- Return only required columns
-- -----------------------------------------------------

EXPLAIN ANALYZE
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



-- =====================================================
-- QUERY 2
-- PRODUCT AVERAGE RATING
-- =====================================================


-- -----------------------------------------------------
-- BEFORE OPTIMIZATION
-- Inefficient:
-- SELECT *
-- Large join without dedicated review index
-- -----------------------------------------------------

EXPLAIN ANALYZE
SELECT *
FROM products p
JOIN reviews r
    ON p.product_id = r.product_id
GROUP BY
    p.product_id,
    p.name
HAVING AVG(r.rating) > 4;


-- -----------------------------------------------------
-- CREATE APPROPRIATE INDEX
-- -----------------------------------------------------

CREATE INDEX IF NOT EXISTS idx_reviews_product_rating
ON reviews(product_id, rating);


-- -----------------------------------------------------
-- AFTER OPTIMIZATION
-- Select only required columns
-- Use explicit aggregation
-- -----------------------------------------------------

EXPLAIN ANALYZE
SELECT
    p.product_id,
    p.name,
    ROUND(AVG(r.rating), 2) AS average_rating
FROM products p
INNER JOIN reviews r
    ON p.product_id = r.product_id
GROUP BY
    p.product_id,
    p.name
HAVING AVG(r.rating) > 4
ORDER BY average_rating DESC;