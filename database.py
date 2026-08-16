import sqlite3
import pandas as pd
import logging
import os
from typing import Optional

DB_FLAT = "sales.db"

def load_to_database(
    df: pd.DataFrame,
    product_summary: Optional[pd.DataFrame] = None,
    db_path: str = DB_FLAT,
    replace: bool = True
) -> None:
    logging.info(f"Loading data into {db_path}...")
    if replace and os.path.exists(db_path):
        os.remove(db_path)
        logging.info(f"Removed existing database: {db_path}")

    conn = sqlite3.connect(db_path)
    df.to_sql("orders", conn, if_exists="replace", index=False)
    logging.info(f"Loaded {len(df)} rows into 'orders' table.")
    if product_summary is not None:
        product_summary.to_sql("product_summary", conn, if_exists="replace", index=False)
        logging.info(f"Loaded {len(product_summary)} rows into 'product_summary' table.")
    conn.close()
    logging.info(f"Database load complete: {db_path}")

def query_database(query: str, db_path: str = DB_FLAT) -> pd.DataFrame:
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df