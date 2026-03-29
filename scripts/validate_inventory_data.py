import sqlite3
import pandas as pd

DB_PATH = "data/structured/company.db"

def check_inventory():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()

    print("\n📦 INVENTORY TABLE DATA\n")
    print(df)

if __name__ == "__main__":
    check_inventory()
