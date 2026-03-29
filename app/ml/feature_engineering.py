import sqlite3
import pandas as pd

DB_PATH = "data/structured/company.db"


def build_anomaly_features():
    """
    Builds feature dataset for anomaly detection from sales_transactions.
    """

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        """
        SELECT transaction_date, product_id, units_sold, unit_price
        FROM sales_transactions
        ORDER BY product_id, transaction_date
        """,
        conn
    )

    conn.close()

    if df.empty:
        raise ValueError("sales_transactions table is empty.")

    # Convert date
    df["transaction_date"] = pd.to_datetime(df["transaction_date"])

    # Time-based features
    df["day_of_week"] = df["transaction_date"].dt.dayofweek
    df["week_of_month"] = df["transaction_date"].dt.day // 7 + 1

    # Rolling statistics per product
    df["rolling_avg_7"] = (
        df.groupby("product_id")["units_sold"]
        .rolling(window=7, min_periods=1)
        .mean()
        .reset_index(level=0, drop=True)
    )

    df["rolling_std_7"] = (
        df.groupby("product_id")["units_sold"]
        .rolling(window=7, min_periods=1)
        .std()
        .fillna(0)
        .reset_index(level=0, drop=True)
    )

    # Final feature set
    feature_df = df[
        [
            "transaction_date",
            "product_id",
            "units_sold",
            "unit_price",
            "day_of_week",
            "week_of_month",
            "rolling_avg_7",
            "rolling_std_7"
        ]
    ]

    return feature_df
