import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join("data", "structured", "company.db")

def execute_sql_query(query: str) -> pd.DataFrame:
    """
    Executes a SQL query on the SQLite database and returns a DataFrame.
    Raises errors explicitly (no silent failures).
    """
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError("Database not found. Initialize database first.")

    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        raise RuntimeError(f"SQL execution failed: {e}")
