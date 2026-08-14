import pandas as pd
import logging
from validation import validate_sales_data, print_validation_report
from cleaning import clean_sales_data
from transformation import transform_sales_data, save_transformed_data

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

df = pd.read_csv("sales_data.csv")

# 1. Validate
report = validate_sales_data(df)
print_validation_report(report)
if not report["valid"]:
    raise SystemExit("Validation failed. Stopping pipeline.")

# 2. Clean
df_clean = clean_sales_data(df)

# 3. Transform
df_trans, aggs = transform_sales_data(df_clean)
save_transformed_data(df_trans, aggs, "final_report.xlsx")

print("Pipeline complete.")