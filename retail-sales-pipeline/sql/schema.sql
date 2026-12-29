-- Star schema: one fact table (events) surrounded by dimensions (descriptions).
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;

CREATE TABLE dim_customer (
    customer_id   INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    city          TEXT NOT NULL
);

CREATE TABLE dim_product (
    product_id   INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL,
    unit_price   REAL NOT NULL
);

CREATE TABLE fact_sales (
    order_id    INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES dim_customer (customer_id),
    product_id  INTEGER NOT NULL REFERENCES dim_product (product_id),
    order_date  TEXT    NOT NULL,
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    amount      REAL    NOT NULL
);
