-- =====================================================
-- PHASE 4: SQL QUERIES
-- E-Commerce Management System
-- =====================================================


-- =====================================================
-- BASIC QUERIES
-- =====================================================


-- -----------------------------------------------------
-- 1. Display all products
-- -----------------------------------------------------

SELECT
    product_id,
    category_id,
    name,
    description,
    price,
    stock
FROM products
ORDER BY product_id;


-- -----------------------------------------------------
-- 2. Display products in a specific category
-- Example: category_id = 1
-- -----------------------------------------------------

SELECT
    product_id,
    category_id,
    name,
    description,
    price,
    stock
FROM products
WHERE category_id = 1
ORDER BY name;


-- -----------------------------------------------------
-- 3. Find products that are out of stock
-- -----------------------------------------------------

SELECT
    product_id,
    name,
    price,
    stock
FROM products
WHERE stock = 0
ORDER BY product_id;


-- -----------------------------------------------------
-- 4. Show all orders placed by a user
-- Example: user_id = 1
-- -----------------------------------------------------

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


-- -----------------------------------------------------
-- 5. Count the total number of users
-- -----------------------------------------------------

SELECT
    COUNT(*) AS total_users
FROM users;



-- =====================================================
-- INTERMEDIATE QUERIES
-- =====================================================


-- -----------------------------------------------------
-- 1. Find the top 5 best-selling products
-- Based on total quantity sold
-- -----------------------------------------------------

SELECT
    p.product_id,
    p.name,
    SUM(oi.quantity) AS total_quantity_sold
FROM products p
INNER JOIN order_items oi
    ON p.product_id = oi.product_id
INNER JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.status <> 'cancelled'
GROUP BY
    p.product_id,
    p.name
ORDER BY
    total_quantity_sold DESC
LIMIT 5;


-- -----------------------------------------------------
-- 2. Calculate total sales
-- -----------------------------------------------------

SELECT
    SUM(total_amount) AS total_sales
FROM orders
WHERE status <> 'cancelled';


-- -----------------------------------------------------
-- 3. Find the customer who placed the most orders
-- -----------------------------------------------------

SELECT
    u.user_id,
    u.name,
    u.email,
    COUNT(o.order_id) AS total_orders
FROM users u
INNER JOIN orders o
    ON u.user_id = o.user_id
GROUP BY
    u.user_id,
    u.name,
    u.email
ORDER BY
    total_orders DESC
LIMIT 1;


-- -----------------------------------------------------
-- 4. Display monthly sales
-- -----------------------------------------------------

SELECT
    DATE_TRUNC('month', order_date) AS sales_month,
    SUM(total_amount) AS monthly_sales
FROM orders
WHERE status <> 'cancelled'
GROUP BY
    DATE_TRUNC('month', order_date)
ORDER BY
    sales_month;


-- -----------------------------------------------------
-- 5. Show products with an average rating above 4
-- -----------------------------------------------------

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
HAVING
    AVG(r.rating) > 4
ORDER BY
    average_rating DESC;