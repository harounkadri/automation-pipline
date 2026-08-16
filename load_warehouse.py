import pandas as pd
import sqlite3
import logging
from warehouse import DB_WAREHOUSE

def load_dimensions(conn, df: pd.DataFrame) -> dict:
    cursor = conn.cursor()
    
    # Date Dimension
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

    # Product Dimension
    product_mapping = {}
    products = df[["Product Name", "Product Reference"]].drop_duplicates()
    for _, row in products.iterrows():
        cursor.execute("""
            INSERT INTO dim_product (product_name, product_reference, base_price) 
            VALUES (?, ?, 0)
        """, (row["Product Name"], row["Product Reference"]))
        product_mapping[row["Product Name"]] = cursor.lastrowid

    # Customer Dimension
    customer_mapping = {}
    customers = df[["First Name", "Last Name"]].drop_duplicates()
    for _, row in customers.iterrows():
        full_name = f"{row['First Name']} {row['Last Name']}"
        cursor.execute("""
            INSERT INTO dim_customer (first_name, last_name, full_name) 
            VALUES (?, ?, ?)
        """, (row["First Name"], row["Last Name"], full_name))
        customer_mapping[(row["First Name"], row["Last Name"])] = cursor.lastrowid

    # Wilaya Dimension
    wilaya_mapping = {}
    for wilaya in df["Wilaya"].drop_duplicates():
        cursor.execute("INSERT OR IGNORE INTO dim_wilaya (wilaya_name) VALUES (?)", (wilaya,))
        cursor.execute("SELECT wilaya_id FROM dim_wilaya WHERE wilaya_name = ?", (wilaya,))
        wilaya_mapping[wilaya] = cursor.fetchone()[0]

    # Status Dimension
    status_mapping = {}
    for status in df["Order Status"].drop_duplicates():
        cursor.execute("INSERT OR IGNORE INTO dim_status (status_name) VALUES (?)", (status,))
        cursor.execute("SELECT status_id FROM dim_status WHERE status_name = ?", (status,))
        status_mapping[status] = cursor.fetchone()[0]

    # Payment Dimension
    payment_mapping = {}
    for payment in df["Payment Method"].drop_duplicates():
        cursor.execute("INSERT OR IGNORE INTO dim_payment (payment_method) VALUES (?)", (payment,))
        cursor.execute("SELECT payment_id FROM dim_payment WHERE payment_method = ?", (payment,))
        payment_mapping[payment] = cursor.fetchone()[0]

    conn.commit()
    return {
        "date": date_mapping,
        "product": product_mapping,
        "customer": customer_mapping,
        "wilaya": wilaya_mapping,
        "status": status_mapping,
        "payment": payment_mapping
    }

def load_facts(conn, df: pd.DataFrame, mappings: dict) -> None:
    cursor = conn.cursor()
    for _, row in df.iterrows():
        date_id = int(pd.to_datetime(row["Order Date"]).strftime("%Y%m%d"))
        product_id = mappings["product"].get(row["Product Name"])
        customer_id = mappings["customer"].get((row["First Name"], row["Last Name"]))
        wilaya_id = mappings["wilaya"].get(row["Wilaya"])
        status_id = mappings["status"].get(row["Order Status"])
        payment_id = mappings["payment"].get(row["Payment Method"])

        order_num = int(row["Order ID"].replace("ORD-", "")) if isinstance(row["Order ID"], str) else row["Order ID"]

        cursor.execute("""
            INSERT OR REPLACE INTO sales_facts (
                order_id, date_id, product_id, customer_id, wilaya_id,
                status_id, payment_id, quantity, unit_price, total_amount
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            order_num,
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

def load_warehouse(csv_file: str = "sales_data.csv", db_path: str = DB_WAREHOUSE) -> None:
    logging.info(f"Loading data into warehouse: {db_path}")
    df = pd.read_csv(csv_file)
    logging.info(f"Read {len(df)} rows from {csv_file}")
    conn = sqlite3.connect(db_path)
    mappings = load_dimensions(conn, df)
    load_facts(conn, df, mappings)
    conn.close()
    logging.info("Warehouse load complete.")