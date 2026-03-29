import pandas as pd
import random
import numpy as np
from datetime import datetime, timedelta

# -----------------------------
# CONFIGURATION
# -----------------------------

OUTPUT_PATH = "data/structured/sales_transactions.csv"

PRODUCTS = {
    "Webcam Pro": {"base_price": 4000, "base_demand": 180},
    "Laptop": {"base_price": 75000, "base_demand": 90},
    "Mouse": {"base_price": 500, "base_demand": 300},
    "Keyboard": {"base_price": 1500, "base_demand": 220},
    "Headphones": {"base_price": 2500, "base_demand": 200},
    "Monitor": {"base_price": 12000, "base_demand": 130},
}

SEASONALITY = {
    1: 0.9,   # Q1
    2: 1.0,   # Q2
    3: 1.05,  # Q3
    4: 1.25   # Q4
}

START_DATE = datetime(2023, 1, 1)
WEEKS = 104  # 2 years


# -----------------------------
# DATA GENERATION
# -----------------------------

rows = []
current_date = START_DATE

for week in range(WEEKS):
    for product, info in PRODUCTS.items():
        base_price = info["base_price"]
        base_demand = info["base_demand"]

        # Price fluctuates ±10%
        current_price = round(base_price * random.uniform(0.9, 1.1), 2)

        # Determine quarter
        month = current_date.month
        quarter = (month - 1) // 3 + 1
        seasonal_factor = SEASONALITY[quarter]

        # Price elasticity (CRITICAL FIX)
        price_effect = base_price / current_price

        # Noise
        noise = np.random.normal(0, 8)

        units_sold = (
            base_demand
            * seasonal_factor
            * price_effect
            + noise
        )

        units_sold = max(0, int(units_sold))

        rows.append({
            "transaction_date": current_date.strftime("%Y-%m-%d"),
            "product_id": product,
            "units_sold": units_sold,
            "unit_price": current_price
        })

    current_date += timedelta(weeks=1)

df = pd.DataFrame(rows)
df.to_csv(OUTPUT_PATH, index=False)

print("✅ Synthetic sales transaction data generated")
print(f"Total records: {len(df)}")
