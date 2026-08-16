import sqlite3
import logging
import os

DB_WAREHOUSE = "sales_warehouse.db"

def create_star_schema(db_path: str = DB_WAREHOUSE) -> None:
    if os.path.exists(db_path):
        os.remove(db_path)
        logging.info(f"Removed existing database: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Dimensions
    cursor.execute("""
        CREATE TABLE dim_date (
            date_id INTEGER PRIMARY KEY,
            full_date TEXT NOT NULL,
            year INTEGER NOT NULL,
            month INTEGER NOT NULL,
            month_name TEXT NOT NULL,
            quarter INTEGER NOT NULL,
            day_of_week INTEGER NOT NULL,
            day_name TEXT NOT NULL,
            year_month TEXT NOT NULL,
            is_weekend INTEGER NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE dim_product (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            product_reference TEXT NOT NULL,
            base_price REAL NOT NULL,
            category TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE dim_customer (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            full_name TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE dim_wilaya (
            wilaya_id INTEGER PRIMARY KEY AUTOINCREMENT,
            wilaya_name TEXT NOT NULL UNIQUE
        )
    """)
    cursor.execute("""
        CREATE TABLE dim_status (
            status_id INTEGER PRIMARY KEY AUTOINCREMENT,
            status_name TEXT NOT NULL UNIQUE
        )
    """)
    cursor.execute("""
        CREATE TABLE dim_payment (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            payment_method TEXT NOT NULL UNIQUE
        )
    """)

    # Fact table
    cursor.execute("""
        CREATE TABLE sales_facts (
            order_id INTEGER PRIMARY KEY,
            date_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            customer_id INTEGER NOT NULL,
            wilaya_id INTEGER NOT NULL,
            status_id INTEGER NOT NULL,
            payment_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_amount REAL NOT NULL,
            FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
            FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
            FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
            FOREIGN KEY (wilaya_id) REFERENCES dim_wilaya(wilaya_id),
            FOREIGN KEY (status_id) REFERENCES dim_status(status_id),
            FOREIGN KEY (payment_id) REFERENCES dim_payment(payment_id)
        )
    """)

    # Indexes
    cursor.execute("CREATE INDEX idx_facts_date ON sales_facts(date_id)")
    cursor.execute("CREATE INDEX idx_facts_product ON sales_facts(product_id)")
    cursor.execute("CREATE INDEX idx_facts_customer ON sales_facts(customer_id)")
    cursor.execute("CREATE INDEX idx_facts_wilaya ON sales_facts(wilaya_id)")
    cursor.execute("CREATE INDEX idx_facts_status ON sales_facts(status_id)")

    conn.commit()
    conn.close()
    logging.info(f"Star schema created: {db_path}")

def create_postgresql_schema(sql_file: str = "sales_warehouse.sql") -> None:
    with open(sql_file, "w", encoding="utf-8") as f:
        f.write("""
-- PostgreSQL Star Schema with Partitioning
CREATE TABLE dim_date (...);
CREATE TABLE dim_product (...);
CREATE TABLE dim_customer (...);
CREATE TABLE dim_wilaya (...);
CREATE TABLE dim_status (...);
CREATE TABLE dim_payment (...);
CREATE TABLE sales_facts (...) PARTITION BY RANGE (date_id);
-- Add monthly partitions as needed.
""")
    logging.info(f"PostgreSQL schema exported to {sql_file}")