import pandas as pd
import logging
from typing import Dict, List, Optional

logging.basicConfig(level=logging.INFO)

DEFAULT_REQUIRED_COLUMNS = [
    "Order ID", "Order Date", "First Name", "Last Name",
    "Product Name", "Product Reference", "Quantity",
    "Unit Price ($)", "Total ($)", "Order Status",
    "Payment Method", "Wilaya"
]
DEFAULT_DATE_COLUMNS = ["Order Date"]
DEFAULT_NUMERIC_COLUMNS = ["Quantity", "Unit Price ($)", "Total ($)"]

def validate_sales_data(
    df: pd.DataFrame,
    required_columns: Optional[List[str]] = None,
    date_columns: Optional[List[str]] = None,
    numeric_columns: Optional[List[str]] = None,
    missing_threshold: float = 20.0
) -> Dict:
    """Validate sales data. Returns dict with keys: valid, errors, warnings, missing_pct."""
    if required_columns is None:
        required_columns = DEFAULT_REQUIRED_COLUMNS
    if date_columns is None:
        date_columns = DEFAULT_DATE_COLUMNS
    if numeric_columns is None:
        numeric_columns = DEFAULT_NUMERIC_COLUMNS

    result = {
        "valid": True,
        "errors": [],
        "warnings": [],
        "missing_pct": {}
    }

    # 1. Required columns
    missing_cols = [c for c in required_columns if c not in df.columns]
    if missing_cols:
        result["errors"].append(f"Missing columns: {missing_cols}")
        result["valid"] = False

    # 2. Missing percentages (only for columns that exist)
    for col in df.columns:
        pct = df[col].isnull().mean() * 100
        if pct > 0:
            result["missing_pct"][col] = round(pct, 2)
            if pct > missing_threshold:
                result["warnings"].append(f"'{col}' missing {pct:.1f}% (>{missing_threshold}%)")

    # 3. Date columns
    for col in date_columns:
        if col in df.columns:
            try:
                pd.to_datetime(df[col], errors='raise')
            except Exception as e:
                result["errors"].append(f"'{col}' not valid date: {e}")
                result["valid"] = False

    # 4. Numeric columns
    for col in numeric_columns:
        if col in df.columns:
            try:
                pd.to_numeric(df[col], errors='raise')
            except Exception as e:
                result["errors"].append(f"'{col}' not numeric: {e}")
                result["valid"] = False

    # 5. Duplicate Order IDs (warning)
    if "Order ID" in df.columns:
        dup = df["Order ID"].duplicated().sum()
        if dup:
            result["warnings"].append(f"{dup} duplicate Order IDs found.")

    return result

def print_validation_report(result: Dict) -> None:
    """Print a minimal validation summary."""
    print("\n" + "="*50)
    print("VALIDATION SUMMARY")
    print("="*50)
    print(f"Status: {'✅ PASSED' if result['valid'] else '❌ FAILED'}")
    if result["errors"]:
        print("\n🚨 Errors:")
        for e in result["errors"]:
            print(f"  - {e}")
    if result["warnings"]:
        print("\n⚠️ Warnings:")
        for w in result["warnings"]:
            print(f"  - {w}")
    if result["missing_pct"]:
        print("\n📊 Missing values:")
        for col, pct in result["missing_pct"].items():
            print(f"  {col}: {pct}%")
    print("="*50)

if __name__ == "__main__":
    # Quick self‑test
    try:
        df = pd.read_csv("sales_data.csv")
        report = validate_sales_data(df)
        print_validation_report(report)
    except FileNotFoundError:
        print("Run generate_sales_data.py first to create sales_data.csv")