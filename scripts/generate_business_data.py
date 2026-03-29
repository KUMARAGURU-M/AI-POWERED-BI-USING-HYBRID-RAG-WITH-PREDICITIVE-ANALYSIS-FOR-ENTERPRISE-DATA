import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# -----------------------------
# CONFIGURATION
# -----------------------------

START_DATE = "2023-01-01"
END_DATE = "2024-12-31"
FREQUENCY = "W"  # Weekly data

PRODUCTS = {
    "Laptop": {"price": 75000, "base_demand": 110},
    "Webcam Pro": {"price": 4000, "base_demand": 150},
    "Mouse": {"price": 500, "base_demand": 400},
    "Keyboard": {"price": 1500, "base_demand": 220},
    "Monitor": {"price": 12000, "base_demand": 130},
    "Headphones": {"price": 2000, "base_demand": 180},
    "Printer": {"price": 9000, "base_demand": 70},
    "Router": {"price": 3500, "base_demand": 160},
}

# Seasonal multipliers by quarter
SEASONAL_MULTIPLIER = {
    1: 1.0,   # Q1
    2: 1.1,   # Q2
    3: 1.25,  # Q3
    4: 1.4    # Q4
}

# -----------------------------
# DATA GENERATION
# -----------------------------

dates = pd.date_range(start=START_DATE, end=END_DATE, freq=FREQUENCY)

records = []

for date in dates:
    quarter = (date.month - 1) // 3 + 1

    for product, info in PRODUCTS.items():
        base = info["base_demand"]
        price = info["price"]

        # Seasonal effect
        demand = base * SEASONAL_MULTIPLIER[quarter]

        # Product-specific adjustments
        if product == "Webcam Pro" and quarter in [2, 3]:
            demand *= 1.15
        if product == "Headphones" and quarter == 4:
            demand *= 1.2

        # Random noise (±10%)
        noise = random.uniform(0.9, 1.1)
        demand = int(demand * noise)

        records.append([
            date.strftime("%Y-%m-%d"),
            product,
            max(demand, 1),
            price
        ])

# -----------------------------
# SAVE TO CSV
# -----------------------------

df = pd.DataFrame(
    records,
    columns=["transaction_date", "product_id", "units_sold", "unit_price"]
)

df.to_csv("data/structured/sales_transactions.csv", index=False)

print("✅ Business transaction data generated successfully")
print(f"Total records: {len(df)}")
print(df.head())
