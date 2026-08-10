CREATE TABLE payments (
    payment_id SERIAL PRIMARY KEY,

    order_id INTEGER NOT NULL,

    payment_method VARCHAR(30) NOT NULL,

    amount NUMERIC(12, 2) NOT NULL,

    payment_status VARCHAR(30) NOT NULL DEFAULT 'pending',

    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    transaction_id VARCHAR(100) UNIQUE,

    CONSTRAINT fk_payment_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
        ON DELETE CASCADE,

    CONSTRAINT check_payment_amount
        CHECK (amount >= 0),

    CONSTRAINT check_payment_method
        CHECK (
            payment_method IN (
                'cash',
                'card',
                'bank_transfer',
                'easypaisa',
                'jazzcash'
            )
        ),

    CONSTRAINT check_payment_status
        CHECK (
            payment_status IN (
                'pending',
                'completed',
                'failed',
                'refunded'
            )
        )
);