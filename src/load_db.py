import sqlite3
from pathlib import Path
import pandas as pd

# 1. Where the CSVs live and where we want to save the database
ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "processed" / "olist.db"

# 2. Make sure the data/processed folder exists
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# 3. Map CSV filenames to clean SQL table names
tables = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
}

# 4. Connect to SQLite and load each CSV as a table
with sqlite3.connect(DB_PATH) as conn:
    for table_name, csv_file in tables.items():
        df = pd.read_csv(RAW_DIR / csv_file)
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        print(f"Loaded table '{table_name}' ({len(df):,} rows)")

print(f"\nDone! SQLite database saved at: {DB_PATH}")