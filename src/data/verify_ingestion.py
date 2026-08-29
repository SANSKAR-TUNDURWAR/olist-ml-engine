# src/data/verify_ingestion.py
from pathlib import Path
import pandas as pd

EXPECTED_FILES = [
    "olist_customers_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "product_category_name_translation.csv"
]

def verify_raw_data():
    raw_dir = Path("data/raw")
    print("\n--- Day 1 Verification Check ---")
    
    missing_files = []
    for file_name in EXPECTED_FILES:
        file_path = raw_dir / file_name
        if not file_path.exists():
            missing_files.append(file_name)
        else:
            df = pd.read_csv(file_path, nrows=5)
            print(f"✔ Found {file_name:<40} (Columns: {len(df.columns)})")
            
    if missing_files:
        raise FileNotFoundError(f"Missing expected files: {missing_files}")
        
    print("\nAll 9 Olist tables verified.\n")

if __name__ == "__main__":
    verify_raw_data()