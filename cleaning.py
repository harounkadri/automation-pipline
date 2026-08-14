import pandas as pd
import logging
from typing import Optional, Dict, Any

# -------------------- Configuration --------------------
DEFAULT_FILL_VALUES = {
    "Quantity": 1,
    "Unit Price ($)": None,  # will be set to median
    "First Name": "Unknown",
    "Last Name": "Unknown",
    "Product Name": "Unknown",
    "Order Status": "Unknown",
    "Payment Method": "Unknown",
    "Wilaya": "Unknown"
}

# -------------------- Cleaning Functions --------------------
def drop_duplicates(df: pd.DataFrame, subset: Optional[list] = None) -> pd.DataFrame:
    """
    Remove duplicate rows.
    If subset is None, duplicates are identified using all columns.
    """
    before = len(df)
    if subset:
        df = df.drop_duplicates(subset=subset)
    else:
        df = df.drop_duplicates()
    after = len(df)
    if after < before:
        logging.info(f"Removed {before - after} duplicate rows.")
    return df

def fill_missing_values(df: pd.DataFrame, fill_values: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
    """
    Fill missing values in specified columns with given values.
    For numeric columns, if fill value is None, use median.
    For text columns, use provided string.
    """
    if fill_values is None:
        fill_values = DEFAULT_FILL_VALUES.copy()

    # For numeric columns, compute median if fill is None
    numeric_cols = ["Quantity", "Unit Price ($)", "Total ($)"]
    for col in numeric_cols:
        if col in df.columns and col in fill_values and fill_values[col] is None:
            median_val = df[col].median()
            fill_values[col] = median_val
            logging.info(f"Using median {median_val} for '{col}'")

    # Apply fills
    for col, val in fill_values.items():
        if col in df.columns:
            before = df[col].isnull().sum()
            if before > 0:
                df[col] = df[col].fillna(val)
                after = df[col].isnull().sum()
                logging.info(f"Filled {before - after} missing values in '{col}'")

    return df

def drop_missing_dates(df: pd.DataFrame, date_column: str = "Order Date") -> pd.DataFrame:
    """Drop rows where the date column is missing."""
    if date_column in df.columns:
        before = len(df)
        df = df.dropna(subset=[date_column])
        after = len(df)
        if after < before:
            logging.info(f"Dropped {before - after} rows with missing '{date_column}'.")
    return df

def standardise_text_columns(df: pd.DataFrame, columns: Optional[list] = None) -> pd.DataFrame:
    """
    Strip whitespace and convert to title case for specified text columns.
    If columns is None, applies to all object/string columns.
    """
    if columns is None:
        columns = df.select_dtypes(include=['object']).columns.tolist()
    for col in columns:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].str.title()
    return df

def clean_order_id(df: pd.DataFrame, id_column: str = "Order ID") -> pd.DataFrame:
    """Ensure Order ID is string, remove leading/trailing spaces."""
    if id_column in df.columns:
        df[id_column] = df[id_column].astype(str).str.strip()
    return df

def clean_sales_data(
    df: pd.DataFrame,
    fill_values: Optional[Dict[str, Any]] = None,
    drop_date_missing: bool = True,
    remove_duplicates: bool = True
) -> pd.DataFrame:
    """
    Run the complete cleaning pipeline on sales data.
    """
    logging.info("Starting cleaning pipeline...")
    df_clean = df.copy()

    # 1. Drop duplicates
    if remove_duplicates:
        df_clean = drop_duplicates(df_clean)

    # 2. Drop rows with missing Order Date
    if drop_date_missing:
        df_clean = drop_missing_dates(df_clean)

    # 3. Fill missing values
    df_clean = fill_missing_values(df_clean, fill_values)

    # 4. Standardise text columns
    text_cols = ["First Name", "Last Name", "Product Name", "Order Status", "Payment Method", "Wilaya"]
    df_clean = standardise_text_columns(df_clean, text_cols)

    # 5. Clean Order ID
    df_clean = clean_order_id(df_clean)

    # 6. Recalculate Total if Quantity and Unit Price exist (optional)
    if "Quantity" in df_clean.columns and "Unit Price ($)" in df_clean.columns:
        # Only if Total is missing or we want to ensure consistency
        if "Total ($)" in df_clean.columns:
            df_clean["Total ($)"] = df_clean["Quantity"] * df_clean["Unit Price ($)"]

    logging.info("Cleaning complete.")
    return df_clean

# -------------------- Stand-alone test --------------------
if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    try:
        df = pd.read_csv("sales_data.csv")
        print(f"Loaded {len(df)} rows from sales_data.csv")
        df_clean = clean_sales_data(df)
        print(f"\nCleaned data: {len(df_clean)} rows, {len(df_clean.columns)} columns.")
        # Show a sample of cleaned data
        print("\nSample (first 5 rows):")
        print(df_clean.head().to_string())
    except FileNotFoundError:
        print("Run generate_sales_data.py first to create sales_data.csv")
        sys.exit(1)