import sqlite3
import pandas as pd

conn = sqlite3.connect("data/structured/company.db")

df = pd.read_sql_query(
    "SELECT product_id, COUNT(*) as records FROM sales_transactions GROUP BY product_id",
    conn
)

conn.close()

print("\n📊 SALES TRANSACTION COUNTS\n")
print(df)
