CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,

    user_id INTEGER NOT NULL,

    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    status VARCHAR(30) NOT NULL DEFAULT 'pending',

    total_amount NUMERIC(12, 2) NOT NULL DEFAULT 0,

    shipping_address TEXT NOT NULL,

    CONSTRAINT fk_order_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT check_order_total
        CHECK (total_amount >= 0),

    CONSTRAINT check_order_status
        CHECK (
            status IN (
                'pending',
                'confirmed',
                'shipped',
                'delivered',
                'cancelled'
            )
        )
);


CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,

    order_id INTEGER NOT NULL,

    product_id INTEGER NOT NULL,

    quantity INTEGER NOT NULL,

    unit_price NUMERIC(10, 2) NOT NULL,

    CONSTRAINT fk_order_item_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_order_item_product
        FOREIGN KEY (product_id)
        REFERENCES products(product_id)
        ON DELETE RESTRICT,

    CONSTRAINT check_order_item_quantity
        CHECK (quantity > 0),

    CONSTRAINT check_order_item_price
        CHECK (unit_price >= 0),

    CONSTRAINT unique_order_product
        UNIQUE (order_id, product_id)
);