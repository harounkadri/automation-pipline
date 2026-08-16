import sqlite3
import pandas as pd
from warehouse import DB_WAREHOUSE

def run_query(query: str, db_path: str = DB_WAREHOUSE) -> pd.DataFrame:
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def print_query(name: str, df: pd.DataFrame) -> None:
    print(f"\n{'='*60}")
    print(f"📊 {name}")
    print('='*60)
    print(df.to_string(index=False))
    print('='*60)

def decision_support_queries(db_path: str = DB_WAREHOUSE) -> None:
    print("\n" + "="*60)
    print("🚀 DECISION SUPPORT QUERIES - STAR SCHEMA")
    print("="*60)

    # 1. Monthly Revenue Trend
    q1 = """
    SELECT 
        d.year_month,
        SUM(f.total_amount) AS revenue,
        COUNT(f.order_id) AS orders,
        ROUND(AVG(f.total_amount), 2) AS avg_order_value
    FROM sales_facts f
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY d.year_month
    ORDER BY d.year_month
    """
    df1 = run_query(q1, db_path)
    print_query("Monthly Revenue Trend", df1)

    # 2. Top 10 Products by Revenue
    q2 = """
    SELECT 
        p.product_name,
        SUM(f.total_amount) AS revenue,
        SUM(f.quantity) AS units_sold,
        COUNT(f.order_id) AS orders,
        ROUND(AVG(f.unit_price), 2) AS avg_price
    FROM sales_facts f
    JOIN dim_product p ON f.product_id = p.product_id
    GROUP BY p.product_id
    ORDER BY revenue DESC
    LIMIT 10
    """
    df2 = run_query(q2, db_path)
    print_query("Top 10 Products by Revenue", df2)

    # 3. Wilaya Performance
    q3 = """
    SELECT 
        w.wilaya_name,
        SUM(f.total_amount) AS revenue,
        COUNT(f.order_id) AS orders,
        ROUND(AVG(f.total_amount), 2) AS avg_order_value,
        ROUND(SUM(f.total_amount) * 100.0 / (SELECT SUM(total_amount) FROM sales_facts), 2) AS revenue_pct
    FROM sales_facts f
    JOIN dim_wilaya w ON f.wilaya_id = w.wilaya_id
    GROUP BY w.wilaya_id
    ORDER BY revenue DESC
    """
    df3 = run_query(q3, db_path)
    print_query("Wilaya Performance", df3)

    # 4. Order Status Distribution
    q4 = """
    SELECT 
        s.status_name,
        COUNT(f.order_id) AS orders,
        ROUND(COUNT(f.order_id) * 100.0 / (SELECT COUNT(*) FROM sales_facts), 2) AS pct
    FROM sales_facts f
    JOIN dim_status s ON f.status_id = s.status_id
    GROUP BY s.status_id
    ORDER BY orders DESC
    """
    df4 = run_query(q4, db_path)
    print_query("Order Status Distribution", df4)

    # 5. Top 10 Customers by Lifetime Value
    q5 = """
    SELECT 
        c.full_name,
        COUNT(f.order_id) AS orders,
        SUM(f.total_amount) AS lifetime_value,
        ROUND(AVG(f.total_amount), 2) AS avg_order
    FROM sales_facts f
    JOIN dim_customer c ON f.customer_id = c.customer_id
    GROUP BY c.customer_id
    ORDER BY lifetime_value DESC
    LIMIT 10
    """
    df5 = run_query(q5, db_path)
    print_query("Top 10 Customers by Lifetime Value", df5)

    # 6. Payment Method Analysis
    q6 = """
    SELECT 
        p.payment_method,
        COUNT(f.order_id) AS orders,
        SUM(f.total_amount) AS revenue,
        ROUND(AVG(f.total_amount), 2) AS avg_order
    FROM sales_facts f
    JOIN dim_payment p ON f.payment_id = p.payment_id
    GROUP BY p.payment_id
    ORDER BY revenue DESC
    """
    df6 = run_query(q6, db_path)
    print_query("Payment Method Analysis", df6)

    # 7. Quarterly Sales with QoQ Change
    q7 = """
    SELECT 
        d.year,
        d.quarter,
        SUM(f.total_amount) AS revenue,
        COUNT(f.order_id) AS orders,
        ROUND(SUM(f.total_amount) - LAG(SUM(f.total_amount)) OVER (ORDER BY d.year, d.quarter), 2) AS qoq_change
    FROM sales_facts f
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY d.year, d.quarter
    ORDER BY d.year, d.quarter
    """
    df7 = run_query(q7, db_path)
    print_query("Quarterly Sales with QoQ Change", df7)

    # 8. Top 3 Products per Wilaya
    q8 = """
    WITH ranked AS (
        SELECT 
            w.wilaya_name,
            p.product_name,
            SUM(f.quantity) AS units_sold,
            ROW_NUMBER() OVER (PARTITION BY w.wilaya_id ORDER BY SUM(f.quantity) DESC) AS rn
        FROM sales_facts f
        JOIN dim_product p ON f.product_id = p.product_id
        JOIN dim_wilaya w ON f.wilaya_id = w.wilaya_id
        GROUP BY w.wilaya_id, p.product_id
    )
    SELECT wilaya_name, product_name, units_sold
    FROM ranked
    WHERE rn <= 3
    ORDER BY wilaya_name, units_sold DESC
    """
    df8 = run_query(q8, db_path)
    print_query("Top 3 Products per Wilaya", df8)