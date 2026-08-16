#!/usr/bin/env python
import os
import sys
import logging
import pandas as pd
from generate_sales_data import generate_sales_data
from validation import validate_sales_data, print_validation_report
from cleaning import clean_sales_data
from transformation import transform_sales_data, save_transformed_data
from database import load_to_database
from warehouse import create_star_schema, create_postgresql_schema
from load_warehouse import load_warehouse
from queries import decision_support_queries

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Global state (shared across steps)
INPUT_CSV = "sales_data.csv"
EXCEL_REPORT = "transformed_report.xlsx"
DB_FLAT = "sales.db"
DB_WAREHOUSE = "sales_warehouse.db"
TEMP_CSV = "temp_cleaned.csv"

df_raw = None
df_clean = None
df_trans = None
aggregations = None

# ------------------------------------------------------------
#  Step definitions (order matters for dependencies)
# ------------------------------------------------------------
steps = []

def ensure_csv():
    """Generate CSV if missing and load into df_raw."""
    global df_raw
    if not os.path.exists(INPUT_CSV):
        print(f"\n📄 {INPUT_CSV} not found. Generating 1,000 rows...")
        generate_sales_data()
    df_raw = pd.read_csv(INPUT_CSV)
    print(f"✅ Loaded {len(df_raw)} rows from {INPUT_CSV}")

# ---- Step 1: Validate ----
def step_validate():
    global df_raw
    ensure_csv()
    print("\n🔍 Validating data...")
    report = validate_sales_data(df_raw)
    print_validation_report(report)
    if report["valid"]:
        print("✅ Validation passed.")
        return True
    else:
        print("❌ Validation failed. Check errors above.")
        return False

# ---- Step 2: Clean ----
def step_clean():
    global df_raw, df_clean
    ensure_csv()
    print("\n🧹 Cleaning data...")
    df_clean = clean_sales_data(df_raw)
    print(f"✅ Cleaning complete. {len(df_clean)} rows.")
    return True

# ---- Step 3: Transform & Excel ----
def step_transform():
    global df_clean, df_trans, aggregations
    if df_clean is None:
        print("⚠️  Data not cleaned yet. Running cleaning first...")
        if not step_clean():
            return False
    print("\n🔄 Transforming data...")
    df_trans, aggregations = transform_sales_data(df_clean)
    save_transformed_data(df_trans, aggregations, EXCEL_REPORT)
    print(f"✅ Transformation complete. Excel report saved as '{EXCEL_REPORT}'")
    return True

# ---- Step 4: Flat DB ----
def step_flat_db():
    global df_trans, aggregations
    if df_trans is None or aggregations is None:
        print("⚠️  Data not transformed yet. Running transformation first...")
        if not step_transform():
            return False
    print("\n💾 Loading flat database...")
    load_to_database(df_trans, aggregations["Sales by Product"], DB_FLAT)
    print(f"✅ Flat database saved as '{DB_FLAT}'")
    return True

# ---- Step 5: Warehouse ----
def step_warehouse():
    global df_clean
    if df_clean is None:
        print("⚠️  Data not cleaned yet. Running cleaning first...")
        if not step_clean():
            return False
    print("\n🏗️  Creating Data Warehouse...")
    create_star_schema(DB_WAREHOUSE)
    df_clean.to_csv(TEMP_CSV, index=False)
    load_warehouse(TEMP_CSV, DB_WAREHOUSE)
    os.remove(TEMP_CSV)
    create_postgresql_schema()
    print(f"✅ Warehouse loaded to '{DB_WAREHOUSE}'")
    return True

# ---- Step 6: Queries ----
def step_queries():
    if not os.path.exists(DB_WAREHOUSE):
        print("⚠️  Warehouse not built. Building warehouse first...")
        if not step_warehouse():
            return False
    print("\n📊 Running decision-support queries...")
    decision_support_queries()
    return True

# ---- Build the step list (order of appearance) ----
# Each entry: (display_name, function, key)
step_defs = [
    ("Validate data", step_validate, "validate"),
    ("Clean data", step_clean, "clean"),
    ("Transform & Excel report", step_transform, "transform"),
    ("Load flat SQLite DB", step_flat_db, "flat_db"),
    ("Build Data Warehouse (Star Schema)", step_warehouse, "warehouse"),
    ("Run decision-support queries", step_queries, "queries"),
]

# ------------------------------------------------------------
#  Menu and main loop
# ------------------------------------------------------------
def show_menu(available):
    """Display remaining steps."""
    print("\n" + "="*50)
    print("📋 AUTOMATION PIPELINE MENU")
    print("="*50)
    if not available:
        print("✅ All steps have been completed!")
        return
    for idx, (name, func, key) in enumerate(available, start=1):
        print(f"{idx}. {name}")
    print("0. Exit")
    print("="*50)

def run_all(available):
    """Run all remaining steps in order."""
    print("\n🚀 Running all remaining steps...")
    # We iterate over a copy because we'll remove items as we go
    for item in available[:]:  # copy
        name, func, key = item
        print(f"\n--- Running: {name} ---")
        success = func()
        if success:
            # Remove the step from available (in the outer list)
            # We'll do this in the main loop, but here we need to modify the list.
            # Since we are iterating over a copy, we can remove from original.
            # Actually, we need to remove from the original list.
            # We'll handle it in the main loop: after each step we remove.
            pass
        else:
            print(f"❌ Step '{name}' failed. Stopping.")
            break
    # The main loop will re-evaluate available list

def main():
    global df_raw, df_clean, df_trans, aggregations
    # Initially ensure CSV is available
    ensure_csv()

    available = step_defs[:]  # copy

    while True:
        show_menu(available)
        if not available:
            print("All steps done. Press Enter to exit.")
            input()
            break
        choice = input("Enter your choice (0 or number): ").strip()
        if choice == '0':
            print("👋 Goodbye!")
            break

        try:
            idx = int(choice) - 1
            if idx < 0 or idx >= len(available):
                print("❌ Invalid choice. Please enter a number from the list.")
                continue
            # Get the selected step
            name, func, key = available[idx]
            print(f"\n--- Running: {name} ---")
            success = func()
            if success:
                # Remove the step from the available list
                available.pop(idx)
                print(f"✅ '{name}' completed and removed from options.")
            else:
                print(f"❌ '{name}' failed. You can try again.")
        except ValueError:
            print("❌ Please enter a number.")

        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()