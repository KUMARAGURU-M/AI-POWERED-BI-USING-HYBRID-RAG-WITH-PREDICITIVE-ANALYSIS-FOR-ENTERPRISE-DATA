import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join("data", "structured", "company.db")

TABLES = {
    "sales": ["id", "product", "quantity", "price", "date"],
    "hr": ["id", "name", "role", "salary", "date_joined"],
    "finance": ["id", "department", "budget", "spent", "date"]
}

def init_database():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create tables
    cursor.execute("""
        CREATE TABLE sales (
            id INTEGER,
            product TEXT,
            quantity INTEGER,
            price REAL,
            date TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE hr (
            id INTEGER,
            name TEXT,
            role TEXT,
            salary REAL,
            date_joined TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE finance (
            id INTEGER,
            department TEXT,
            budget REAL,
            spent REAL,
            date TEXT
        )
    """)

    # Load CSV data safely
    for table, columns in TABLES.items():
        csv_path = os.path.join("data", "structured", f"{table}.csv")

        if not os.path.exists(csv_path):
            print(f"⚠️ CSV missing: {csv_path}. Skipping.")
            continue

        try:
            df = pd.read_csv(csv_path)

            if df.empty:
                print(f"⚠️ CSV empty: {csv_path}. Skipping.")
                continue

            df = df[columns]  # enforce schema
            df.to_sql(table, conn, if_exists="append", index=False)

        except Exception as e:
            print(f"❌ Failed loading {csv_path}: {e}")

    conn.commit()
    conn.close()

def get_db_schema() -> str:
    return """
    Table sales(id, product, quantity, price, date)
    Table hr(id, name, role, salary, date_joined)
    Table finance(id, department, budget, spent, date)
    """

def get_recent_sales_data(product_name: str) -> dict | None:
    """
    Fetches the most recent sales record for a given product.

    Returns:
        dict with unit_price, units_sold, transaction_date
        or None if no data exists
    """
    import sqlite3
    import os

    DB_PATH = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "data",
        "structured",
        "company.db"
    )

    query = """
    SELECT transaction_date, units_sold, unit_price
    FROM sales_transactions
    WHERE product_id = ?
    ORDER BY transaction_date DESC
    LIMIT 1
    """

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(query, (product_name,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return {
            "transaction_date": row[0],
            "units_sold": row[1],
            "unit_price": row[2]
        }

    except Exception as e:
        print(f"[DB ERROR] get_recent_sales_data: {e}")
        return None
