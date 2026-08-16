
-- ==============================================
-- PostgreSQL Star Schema with Partitioning
-- ==============================================

-- 1. Dimension Tables (same as SQLite)

CREATE TABLE dim_date (
    date_id INTEGER PRIMARY KEY,
    full_date DATE NOT NULL,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    quarter INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    day_name TEXT NOT NULL,
    year_month TEXT NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

CREATE TABLE dim_product (
    product_id SERIAL PRIMARY KEY,
    product_name TEXT NOT NULL,
    product_reference TEXT NOT NULL,
    base_price DECIMAL(10,2) NOT NULL,
    category TEXT
);

CREATE TABLE dim_customer (
    customer_id SERIAL PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    full_name TEXT NOT NULL
);

CREATE TABLE dim_wilaya (
    wilaya_id SERIAL PRIMARY KEY,
    wilaya_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_status (
    status_id SERIAL PRIMARY KEY,
    status_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_payment (
    payment_id SERIAL PRIMARY KEY,
    payment_method TEXT NOT NULL UNIQUE
);

-- 2. Fact Table with RANGE Partitioning by date_id

CREATE TABLE sales_facts (
    order_id INTEGER PRIMARY KEY,
    date_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    wilaya_id INTEGER NOT NULL,
    status_id INTEGER NOT NULL,
    payment_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
    FOREIGN KEY (wilaya_id) REFERENCES dim_wilaya(wilaya_id),
    FOREIGN KEY (status_id) REFERENCES dim_status(status_id),
    FOREIGN KEY (payment_id) REFERENCES dim_payment(payment_id)
) PARTITION BY RANGE (date_id);

-- 3. Monthly Partitions (create for each month in 2024-2025)
CREATE TABLE sales_facts_2024_01 PARTITION OF sales_facts
    FOR VALUES FROM (20240101) TO (20240201);

CREATE TABLE sales_facts_2024_02 PARTITION OF sales_facts
    FOR VALUES FROM (20240201) TO (20240301);

-- ... continue for all months in 2024-2025 ...

-- 4. Indexes
CREATE INDEX idx_facts_product ON sales_facts(product_id);
CREATE INDEX idx_facts_customer ON sales_facts(customer_id);
CREATE INDEX idx_facts_wilaya ON sales_facts(wilaya_id);
CREATE INDEX idx_facts_status ON sales_facts(status_id);
