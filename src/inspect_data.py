from pathlib import Path
import pandas as pd

# 1. Build a safe path relative to the project root 
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

# 2. Only inspect the 3 core tables we need
files = [
    "olist_orders_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_order_items_dataset.csv",
]

# 3. Loop through each CSV and print a quick health report
for filename in files:
    path = RAW_DIR / filename
    df = pd.read_csv(path)

    print("=" * 60)
    print(f"FILE: {filename}")
    print(f"Shape (rows, cols): {df.shape}")
    print("\nMissing values per column:")
    print(df.isna().sum())
    print("\nSample rows:")
    print(df.head(3))

    # 4. Special check for the customer table (crucial for retention!)
    if "customer_unique_id" in df.columns:
        print("\n--- KEY CHECK ---")
        print(f"Unique customer_id:        {df['customer_id'].nunique()}")
        print(f"Unique customer_unique_id: {df['customer_unique_id'].nunique()}\n\n")