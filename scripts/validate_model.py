import joblib
import pandas as pd
from sklearn.preprocessing import LabelEncoder

# --------------------------------
# LOAD TRAINED MODEL
# --------------------------------

MODEL_PATH = "models/demand_forecast_model.pkl"
DATA_PATH = "data/structured/sales_transactions.csv"

model = joblib.load(MODEL_PATH)
print("✅ Model loaded successfully")

# --------------------------------
# LOAD BUSINESS DATA (FOR CONTEXT)
# --------------------------------

df = pd.read_csv(DATA_PATH)
df["transaction_date"] = pd.to_datetime(df["transaction_date"])

# --------------------------------
# RECREATE PRODUCT ENCODING
# (Must match training encoding)
# --------------------------------

encoder = LabelEncoder()
df["product_encoded"] = encoder.fit_transform(df["product_id"])

product_mapping = dict(zip(encoder.classes_, encoder.transform(encoder.classes_)))
print("\n📦 Product Encoding Map:")
for k, v in product_mapping.items():
    print(f"{k} → {v}")

# --------------------------------
# FUNCTION TO BUILD MODEL INPUT
# --------------------------------

def build_input(product, month, quarter, price, lag_1, lag_2):
    return pd.DataFrame([{
        "product_encoded": product_mapping[product],
        "month": month,
        "quarter": quarter,
        "unit_price": price,
        "lag_1": lag_1,
        "lag_2": lag_2
    }])

# --------------------------------
# TEST CASES
# --------------------------------

test_cases = [
    {
        "name": "Normal Demand (Webcam Pro)",
        "product": "Webcam Pro",
        "month": 7,
        "quarter": 3,
        "price": 4000,
        "lag_1": 210,
        "lag_2": 200
    },
    {
        "name": "Seasonal Peak (Headphones - Q4)",
        "product": "Headphones",
        "month": 11,
        "quarter": 4,
        "price": 2000,
        "lag_1": 230,
        "lag_2": 220
    },
    {
        "name": "Low Demand Product (Printer)",
        "product": "Printer",
        "month": 6,
        "quarter": 2,
        "price": 9000,
        "lag_1": 75,
        "lag_2": 70
    }
]

# --------------------------------
# RUN VALIDATION
# --------------------------------

print("\n📊 MODEL VALIDATION RESULTS\n")

for case in test_cases:
    X_test = build_input(
        case["product"],
        case["month"],
        case["quarter"],
        case["price"],
        case["lag_1"],
        case["lag_2"]
    )

    prediction = model.predict(X_test)[0]

    print(f"Test Case: {case['name']}")
    print(f"Product: {case['product']}")
    print(f"Lag Values: ({case['lag_2']} → {case['lag_1']})")
    print(f"Predicted Demand: {round(prediction, 2)} units")
    print("-" * 50)
