import pandas as pd
import logging
from typing import Dict, Tuple

def add_derived_columns(df: pd.DataFrame, date_column: str = "Order Date") -> pd.DataFrame:
    """Add Year, Month, Quarter, DayOfWeek, YearMonth."""
    df = df.copy()
    if date_column in df.columns:
        df[date_column] = pd.to_datetime(df[date_column])
        df["Year"] = df[date_column].dt.year
        df["Month"] = df[date_column].dt.month
        df["Quarter"] = df[date_column].dt.quarter
        df["DayOfWeek"] = df[date_column].dt.day_name()
        df["YearMonth"] = df[date_column].dt.to_period("M").astype(str)
    return df

def create_aggregations(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Compute all summary aggregations."""
    aggs = {}

    # Sales by Product
    aggs["Sales by Product"] = (
        df.groupby("Product Name")
        .agg(
            Total_Revenue=("Total ($)", "sum"),
            Total_Quantity=("Quantity", "sum"),
            Order_Count=("Order ID", "count"),
            Avg_Unit_Price=("Unit Price ($)", "mean")
        )
        .reset_index()
        .sort_values("Total_Revenue", ascending=False)
    )

    # Sales by Wilaya
    aggs["Sales by Wilaya"] = (
        df.groupby("Wilaya")
        .agg(
            Total_Revenue=("Total ($)", "sum"),
            Order_Count=("Order ID", "count"),
            Avg_Order_Value=("Total ($)", "mean")
        )
        .reset_index()
        .sort_values("Total_Revenue", ascending=False)
    )

    # Monthly Sales
    aggs["Monthly Sales"] = (
        df.groupby("YearMonth")
        .agg(
            Revenue=("Total ($)", "sum"),
            Orders=("Order ID", "count"),
            Avg_Order_Value=("Total ($)", "mean")
        )
        .reset_index()
        .sort_values("YearMonth")
    )

    # Quarterly Sales
    aggs["Quarterly Sales"] = (
        df.groupby(["Year", "Quarter"])
        .agg(
            Revenue=("Total ($)", "sum"),
            Orders=("Order ID", "count")
        )
        .reset_index()
        .sort_values(["Year", "Quarter"])
    )

    # Top 20 Customers
    aggs["Top Customers"] = (
        df.groupby(["First Name", "Last Name"])
        .agg(
            Total_Spent=("Total ($)", "sum"),
            Order_Count=("Order ID", "count"),
            Avg_Order=("Total ($)", "mean")
        )
        .reset_index()
        .sort_values("Total_Spent", ascending=False)
        .head(20)
    )

    # Order Status Distribution
    aggs["Order Status"] = (
        df["Order Status"]
        .value_counts()
        .reset_index()
        .rename(columns={"index": "Status", "Order Status": "Count"})
    )
    aggs["Order Status"]["Percentage"] = (
        aggs["Order Status"]["Count"] / aggs["Order Status"]["Count"].sum() * 100
    ).round(2)

    # Payment Method Distribution
    aggs["Payment Methods"] = (
        df["Payment Method"]
        .value_counts()
        .reset_index()
        .rename(columns={"index": "Method", "Payment Method": "Count"})
    )
    aggs["Payment Methods"]["Percentage"] = (
        aggs["Payment Methods"]["Count"] / aggs["Payment Methods"]["Count"].sum() * 100
    ).round(2)

    # KPIs
    kpi = pd.DataFrame({
        "Metric": [
            "Total Orders",
            "Total Revenue",
            "Average Order Value",
            "Unique Customers",
            "Unique Products",
            "Unique Wilayas",
            "Cancelled Orders"
        ],
        "Value": [
            len(df),
            df["Total ($)"].sum(),
            df["Total ($)"].mean(),
            df[["First Name", "Last Name"]].drop_duplicates().shape[0],
            df["Product Name"].nunique(),
            df["Wilaya"].nunique(),
            df[df["Order Status"] == "Cancelled"].shape[0]
        ]
    })
    aggs["KPIs"] = kpi

    return aggs

def save_transformed_data(
    df: pd.DataFrame,
    aggregations: Dict[str, pd.DataFrame],
    filename: str = "transformed_report.xlsx"
) -> None:
    """Write transformed data and aggregations to an Excel file."""
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Transformed Data", index=False)
        for sheet_name, agg_df in aggregations.items():
            safe_name = sheet_name[:31].replace(":", "").replace("/", "").replace("\\", "")
            agg_df.to_excel(writer, sheet_name=safe_name, index=False)
    logging.info(f"Transformed data and aggregations saved to {filename}")

def transform_sales_data(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, pd.DataFrame]]:
    """Run full transformation: derived columns + aggregations."""
    logging.info("Starting transformation...")
    df_transformed = add_derived_columns(df)
    aggs = create_aggregations(df_transformed)
    logging.info("Transformation complete.")
    return df_transformed, aggs