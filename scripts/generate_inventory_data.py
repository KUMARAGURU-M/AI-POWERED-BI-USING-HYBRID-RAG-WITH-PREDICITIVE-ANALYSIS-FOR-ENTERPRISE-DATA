import pandas as pd
from datetime import datetime

# -----------------------------
# INVENTORY CONFIGURATION
# -----------------------------

OUTPUT_PATH = "data/structured/inventory.csv"

INVENTORY_DATA = [
    {
        "product_id": "Webcam Pro",
        "current_stock": 180,
        "reorder_level": 120,
        "lead_time_days": 14
    },
    {
        "product_id": "Laptop",
        "current_stock": 90,
        "reorder_level": 70,
        "lead_time_days": 21
    },
    {
        "product_id": "Mouse",
        "current_stock": 350,
        "reorder_level": 200,
        "lead_time_days": 7
    },
    {
        "product_id": "Keyboard",
        "current_stock": 220,
        "reorder_level": 150,
        "lead_time_days": 10
    },
    {
        "product_id": "Headphones",
        "current_stock": 160,
        "reorder_level": 130,
        "lead_time_days": 14
    },
    {
        "product_id": "Monitor",
        "current_stock": 75,
        "reorder_level": 60,
        "lead_time_days": 21
    }
]

for item in INVENTORY_DATA:
    item["last_updated"] = datetime.now().strftime("%Y-%m-%d")

df = pd.DataFrame(INVENTORY_DATA)
df.to_csv(OUTPUT_PATH, index=False)

print("✅ Inventory data generated successfully")
print(df)
