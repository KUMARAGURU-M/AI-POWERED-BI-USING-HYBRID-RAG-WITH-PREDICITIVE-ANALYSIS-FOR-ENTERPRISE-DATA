import sqlite3
import pandas as pd
import os

DB_PATH = "data/structured/company.db"
CSV_PATH = "data/structured/sales_transactions.csv"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Drop old table if exists
cursor.execute("DROP TABLE IF EXISTS sales_transactions")

# Create table
cursor.execute("""
CREATE TABLE sales_transactions (
    transaction_date TEXT,
    product_id TEXT,
    units_sold INTEGER,
    unit_price REAL
)
""")

df = pd.read_csv(CSV_PATH)
df.to_sql("sales_transactions", conn, if_exists="append", index=False)

conn.commit()
conn.close()

print("✅ sales_transactions table loaded into SQLite")
print(f"Rows inserted: {len(df)}")
