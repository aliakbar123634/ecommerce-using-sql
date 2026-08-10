CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,

    name VARCHAR(100) UNIQUE NOT NULL,

    description TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,

    category_id INTEGER NOT NULL,

    name VARCHAR(200) NOT NULL,

    description TEXT,

    price NUMERIC(10, 2) NOT NULL,

    stock INTEGER NOT NULL DEFAULT 0,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_product_category
        FOREIGN KEY (category_id)
        REFERENCES categories(category_id)
        ON DELETE RESTRICT,

    CONSTRAINT check_product_price
        CHECK (price >= 0),

    CONSTRAINT check_product_stock
        CHECK (stock >= 0)
);