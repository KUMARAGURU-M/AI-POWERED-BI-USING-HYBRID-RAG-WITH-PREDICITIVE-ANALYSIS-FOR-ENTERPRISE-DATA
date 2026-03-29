import sqlite3
import pandas as pd

DB_PATH = "data/structured/company.db"


def get_inventory(product_name: str) -> dict:
    """
    Fetch inventory details for a product.
    """
    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT current_stock, reorder_level, lead_time_days
    FROM inventory
    WHERE product_id = ?
    """

    df = pd.read_sql_query(query, conn, params=(product_name,))
    conn.close()

    if df.empty:
        raise ValueError(f"No inventory data found for {product_name}")

    return df.iloc[0].to_dict()


def recommend_inventory_action(
    product_name: str,
    forecast_demand: float
) -> dict:
    """
    Generates inventory recommendation based on
    forecast demand and current stock.
    """

    inventory = get_inventory(product_name)

    current_stock = inventory["current_stock"]
    reorder_level = inventory["reorder_level"]
    lead_time_days = inventory["lead_time_days"]

    # Demand expected during lead time
    lead_time_demand = forecast_demand * (lead_time_days / 30)

    if current_stock < lead_time_demand:
        action = "REORDER"
        reason = (
            f"Current stock ({current_stock}) is insufficient to "
            f"cover forecasted demand during supplier lead time."
        )

    elif current_stock > forecast_demand * 2:
        action = "REDUCE"
        reason = (
            f"Current stock ({current_stock}) is significantly higher "
            f"than expected demand, indicating overstock risk."
        )

    else:
        action = "HOLD"
        reason = (
            f"Current stock ({current_stock}) is adequate to meet "
            f"forecasted demand."
        )

    return {
        "product": product_name,
        "forecast_demand": round(forecast_demand, 2),
        "current_stock": current_stock,
        "lead_time_days": lead_time_days,
        "recommended_action": action,
        "explanation": reason
    }
