"""
Exploratory Data Analysis & Schema Profiling Script
Inspects table shapes, relational keys, missingness, and preliminary target distribution.
"""

from pathlib import Path
import pandas as pd
import numpy as np

RAW_DATA_DIR = Path("data/raw")

def load_tables() -> dict[str, pd.DataFrame]:
    """Loads all core Olist CSVs into memory."""
    files = {
        "customers": "olist_customers_dataset.csv",
        "orders": "olist_orders_dataset.csv",
        "items": "olist_order_items_dataset.csv",
        "payments": "olist_order_payments_dataset.csv",
        "reviews": "olist_order_reviews_dataset.csv",
        "products": "olist_products_dataset.csv",
        "sellers": "olist_sellers_dataset.csv",
    }
    
    data = {}
    print("=" * 60)
    print("STEP 1: LOADING RAW DATASETS")
    print("=" * 60)
    for key, filename in files.items():
        path = RAW_DATA_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing required file: {path}")
        df = pd.read_csv(path)
        data[key] = df
        print(f"[{key.upper():<10}] Loaded {df.shape[0]:>7,} rows × {df.shape[1]:>2} columns")
    return data


def profile_missing_and_types(data: dict[str, pd.DataFrame]) -> None:
    """Profiles missing rates and column data types for every table."""
    print("\n" + "=" * 60)
    print("STEP 2: MISSING VALUE & DATA TYPE PROFILING")
    print("=" * 60)
    
    for name, df in data.items():
        print(f"\n--- Table: {name.upper()} ---")
        null_counts = df.isnull().sum()
        null_pct = (null_counts / len(df)) * 100
        
        profile_df = pd.DataFrame({
            "Dtype": df.dtypes.astype(str),
            "Null Count": null_counts,
            "Null %": null_pct.round(2)
        })
        
        # Display only columns with nulls or top summary
        cols_with_nulls = profile_df[profile_df["Null Count"] > 0]
        if not cols_with_nulls.empty:
            print("Columns containing missing values:")
            print(cols_with_nulls.to_string())
        else:
            print("No missing values detected.")


def verify_relational_integrity(data: dict[str, pd.DataFrame]) -> None:
    """Checks key matching rates across primary/foreign relationships."""
    print("\n" + "=" * 60)
    print("STEP 3: RELATIONAL INTEGRITY CHECK")
    print("=" * 60)
    
    orders = data["orders"]
    customers = data["customers"]
    items = data["items"]
    payments = data["payments"]
    
    # 1. Orders -> Customers
    unmatched_cust = ~orders["customer_id"].isin(customers["customer_id"])
    print(f"Unmatched customer_ids in orders: {unmatched_cust.sum()} (Expected: 0)")
    
    # 2. Order Items -> Orders
    unmatched_orders_items = ~items["order_id"].isin(orders["order_id"])
    print(f"Unmatched order_ids in items: {unmatched_orders_items.sum()} (Expected: 0)")
    
    # 3. Order Payments -> Orders
    unmatched_orders_payments = ~payments["order_id"].isin(orders["order_id"])
    print(f"Unmatched order_ids in payments: {unmatched_orders_payments.sum()} (Expected: 0)")
    
    # 4. Check Order Delivery Status breakdown
    print("\nOrder Status Distribution:")
    print(orders["order_status"].value_counts(normalize=True).mul(100).round(2).to_string())


def analyze_target_and_delays(orders: pd.DataFrame) -> None:
    """Computes baseline delivery timeline metrics and target label imbalance."""
    print("\n" + "=" * 60)
    print("STEP 4: TARGET VARIABLE FORMULATION (DELIVERY DELAYS)")
    print("=" * 60)
    
    df = orders[orders["order_status"] == "delivered"].copy()
    
    # Convert date strings to datetime objects
    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
    for col in date_cols:
        df[col] = pd.to_datetime(df[col])
        
    # Target definition: Actual delivery > Estimated delivery
    df["is_delayed"] = (
        df["order_delivered_customer_date"] > df["order_estimated_delivery_date"]
    ).astype(int)
    
    # Actual delivery duration in days
    df["delivery_duration_days"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / (24 * 3600)
    
    # Estimated delivery duration in days
    df["estimated_duration_days"] = (
        df["order_estimated_delivery_date"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / (24 * 3600)

    print(f"Total delivered orders analyzed: {len(df):,}")
    
    delay_counts = df["is_delayed"].value_counts()
    delay_pct = df["is_delayed"].value_counts(normalize=True) * 100
    
    print("\nTarget Distribution ('is_delayed'):")
    print(f"  Class 0 (On-Time / Early): {delay_counts.get(0, 0):>7,} ({delay_pct.get(0, 0.0):.2f}%)")
    print(f"  Class 1 (Delayed)        : {delay_counts.get(1, 0):>7,} ({delay_pct.get(1, 0.0):.2f}%)")
    
    print("\nDelivery Duration Statistics (Days):")
    print(df[["delivery_duration_days", "estimated_duration_days"]].describe().round(2).to_string())


def run_eda():
    data = load_tables()
    profile_missing_and_types(data)
    verify_relational_integrity(data)
    analyze_target_and_delays(data["orders"])
    print("\n" + "=" * 60)
    print("EDA & Profiling Completed Successfully.")
    print("=" * 60)


if __name__ == "__main__":
    run_eda()