import pandas as pd
import sqlite3
import logging
from warehouse import DB_PATH

def load_dimensions(conn, df: pd.DataFrame) -> dict:
    """
    Load all dimension tables and return mapping dictionaries.
    """
    cursor = conn.cursor()

    # 1. Load dim_date
    date_mapping = {}
    for _, row in df.iterrows():
        date = pd.to_datetime(row["Order Date"])
        date_id = int(date.strftime("%Y%m%d"))
        cursor.execute("""
            INSERT OR IGNORE INTO dim_date (
                date_id, full_date, year, month, month_name, quarter,
                day_of_week, day_name, year_month, is_weekend
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            date_id,
            date.strftime("%Y-%m-%d"),
            date.year,
            date.month,
            date.strftime("%B"),
            date.quarter,
            date.weekday(),
            date.strftime("%A"),
            date.strftime("%Y-%m"),
            1 if date.weekday() >= 5 else 0
        ))
        date_mapping[date_id] = date_id

    # 2. Load dim_product
    product_mapping = {}
    # Get unique products with their details
    products = df[["Product Name", "Product Reference"]].drop_duplicates()
    for _, row in products.iterrows():
        cursor.execute("INSERT INTO dim_product (product_name, product_reference, base_price) VALUES (?, ?, 0)",
                       (row["Product Name"], row["Product Reference"]))
        product_id = cursor.lastrowid
        product_mapping[row["Product Name"]] = product_id

    # Update base prices from original PRODUCTS dict (if available)
    # We'll just use the median from the data

    # 3. Load dim_customer
    customer_mapping = {}
    customers = df[["First Name", "Last Name"]].drop_duplicates()
    for _, row in customers.iterrows():
        full_name = f"{row['First Name']} {row['Last Name']}"
        cursor.execute("INSERT INTO dim_customer (first_name, last_name, full_name) VALUES (?, ?, ?)",
                       (row["First Name"], row["Last Name"], full_name))
        customer_id = cursor.lastrowid
        customer_mapping[(row["First Name"], row["Last Name"])] = customer_id

    # 4. Load dim_wilaya
    wilaya_mapping = {}
    wilayas = df["Wilaya"].drop_duplicates()
    for wilaya in wilayas:
        cursor.execute("INSERT OR IGNORE INTO dim_wilaya (wilaya_name) VALUES (?)", (wilaya,))
        cursor.execute("SELECT wilaya_id FROM dim_wilaya WHERE wilaya_name = ?", (wilaya,))
        wilaya_mapping[wilaya] = cursor.fetchone()[0]

    # 5. Load dim_status
    status_mapping = {}
    statuses = df["Order Status"].drop_duplicates()
    for status in statuses:
        cursor.execute("INSERT OR IGNORE INTO dim_status (status_name) VALUES (?)", (status,))
        cursor.execute("SELECT status_id FROM dim_status WHERE status_name = ?", (status,))
        status_mapping[status] = cursor.fetchone()[0]

    # 6. Load dim_payment
    payment_mapping = {}
    payments = df["Payment Method"].drop_duplicates()
    for payment in payments:
        cursor.execute("INSERT OR IGNORE INTO dim_payment (payment_method) VALUES (?)", (payment,))
        cursor.execute("SELECT payment_id FROM dim_payment WHERE payment_method = ?", (payment,))
        payment_mapping[payment] = cursor.fetchone()[0]

    conn.commit()
    logging.info(f"Loaded dimensions:")
    logging.info(f"  - dim_date: {len(date_mapping)} rows")
    logging.info(f"  - dim_product: {len(product_mapping)} rows")
    logging.info(f"  - dim_customer: {len(customer_mapping)} rows")
    logging.info(f"  - dim_wilaya: {len(wilaya_mapping)} rows")
    logging.info(f"  - dim_status: {len(status_mapping)} rows")
    logging.info(f"  - dim_payment: {len(payment_mapping)} rows")

    return {
        "date": date_mapping,
        "product": product_mapping,
        "customer": customer_mapping,
        "wilaya": wilaya_mapping,
        "status": status_mapping,
        "payment": payment_mapping
    }


def load_facts(conn, df: pd.DataFrame, mappings: dict) -> None:
    """
    Load the fact table using dimension mappings.
    """
    cursor = conn.cursor()

    # For each row, get the dimension IDs
    for _, row in df.iterrows():
        date_id = int(pd.to_datetime(row["Order Date"]).strftime("%Y%m%d"))
        product_id = mappings["product"].get(row["Product Name"])
        customer_id = mappings["customer"].get((row["First Name"], row["Last Name"]))
        wilaya_id = mappings["wilaya"].get(row["Wilaya"])
        status_id = mappings["status"].get(row["Order Status"])
        payment_id = mappings["payment"].get(row["Payment Method"])

        cursor.execute("""
            INSERT OR REPLACE INTO sales_facts (
                order_id, date_id, product_id, customer_id, wilaya_id,
                status_id, payment_id, quantity, unit_price, total_amount
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            int(row["Order ID"].replace("ORD-", "")),
            date_id,
            product_id,
            customer_id,
            wilaya_id,
            status_id,
            payment_id,
            row["Quantity"],
            row["Unit Price ($)"],
            row["Total ($)"]
        ))

    conn.commit()
    logging.info(f"Loaded {len(df)} rows into sales_facts")


def load_warehouse(csv_file: str = "sales_data.csv") -> None:
    """
    Full ETL to load data into the star schema.
    """
    logging.info("Loading data into star schema...")

    # Read CSV
    df = pd.read_csv(csv_file)
    logging.info(f"Read {len(df)} rows from {csv_file}")

    # Connect to database
    conn = sqlite3.connect(DB_PATH)

    # Load dimensions
    mappings = load_dimensions(conn, df)

    # Load facts
    load_facts(conn, df, mappings)

    conn.close()
    logging.info("✅ Data warehouse loaded successfully!")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    load_warehouse()