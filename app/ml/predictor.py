import sqlite3
import pandas as pd
import joblib
from sklearn.preprocessing import LabelEncoder

# -----------------------------
# PATH CONFIGURATION
# -----------------------------

DB_PATH = "data/structured/company.db"
MODEL_PATH = "models/demand_forecast_model.pkl"

# -----------------------------
# LOAD MODEL ONCE
# -----------------------------

model = joblib.load(MODEL_PATH)

# -----------------------------
# DATABASE HELPERS
# -----------------------------

def get_recent_sales(product_name: str):
    """
    Fetch the last 2 sales records for a product.
    Guarantees non-NaN lag values.
    """
    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT units_sold, unit_price
    FROM sales_transactions
    WHERE product_id = ?
    ORDER BY transaction_date DESC
    LIMIT 2
    """

    df = pd.read_sql_query(query, conn, params=(product_name,))
    conn.close()

    if df.empty:
        raise ValueError(f"No sales history found for {product_name}")

    # If only one record exists, duplicate it
    if len(df) == 1:
        df = pd.concat([df, df])

    return df.reset_index(drop=True)


def get_product_encoder():
    """
    Build product encoder from business transaction table.
    """
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(
        "SELECT DISTINCT product_id FROM sales_transactions", conn
    )
    conn.close()

    encoder = LabelEncoder()
    encoder.fit(df["product_id"])

    return encoder


# -----------------------------
# MAIN PREDICTION FUNCTION
# -----------------------------

def predict_demand(
    product_name: str,
    future_month: int,
    future_quarter: int,
    override_price: float = None
) -> dict:
    """
    Predict future demand for a product.
    Supports price override for What-If scenarios.
    """

    # 1. Fetch recent sales
    recent_sales = get_recent_sales(product_name)

    lag_1 = recent_sales.iloc[0]["units_sold"]
    lag_2 = recent_sales.iloc[1]["units_sold"]

    base_price = recent_sales.iloc[0]["unit_price"]
    price = override_price if override_price is not None else base_price

    # 2. Encode product
    encoder = get_product_encoder()
    product_encoded = encoder.transform([product_name])[0]

    # 3. Build model input
    X = pd.DataFrame([{
        "product_encoded": product_encoded,
        "month": future_month,
        "quarter": future_quarter,
        "unit_price": price,
        "lag_1": lag_1,
        "lag_2": lag_2
    }])

    # Safety check (never allow NaN)
    X = X.fillna(0)


    # 4. Predict demand
    prediction = model.predict(X)[0]

    return {
        "product": product_name,
        "month": future_month,
        "quarter": future_quarter,
        "price": round(float(price), 2),
        "predicted_demand": round(float(prediction), 2)
    }
