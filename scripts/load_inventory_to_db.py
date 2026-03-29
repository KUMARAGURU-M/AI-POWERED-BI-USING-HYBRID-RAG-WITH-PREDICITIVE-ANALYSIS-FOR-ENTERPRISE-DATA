import sqlite3
import pandas as pd

DB_PATH = "data/structured/company.db"
CSV_PATH = "data/structured/inventory.csv"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Drop table if exists
cursor.execute("DROP TABLE IF EXISTS inventory")

# Create inventory table
cursor.execute("""
CREATE TABLE inventory (
    product_id TEXT PRIMARY KEY,
    current_stock INTEGER,
    reorder_level INTEGER,
    lead_time_days INTEGER,
    last_updated TEXT
)
""")

df = pd.read_csv(CSV_PATH)
df.to_sql("inventory", conn, if_exists="append", index=False)

conn.commit()
conn.close()

print("✅ Inventory table loaded into SQLite")
print(f"Rows inserted: {len(df)}")
