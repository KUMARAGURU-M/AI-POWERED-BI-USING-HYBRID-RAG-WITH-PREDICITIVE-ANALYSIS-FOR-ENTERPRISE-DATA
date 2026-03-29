import pandas as pd
from sklearn.preprocessing import LabelEncoder

# -----------------------------
# LOAD BUSINESS TRANSACTION DATA
# -----------------------------

df = pd.read_csv("data/structured/sales_transactions.csv")

# Convert date column
df["transaction_date"] = pd.to_datetime(df["transaction_date"])

# Sort properly
df = df.sort_values(by=["product_id", "transaction_date"])

# -----------------------------
# FEATURE ENGINEERING
# -----------------------------

# Time-based features
df["month"] = df["transaction_date"].dt.month
df["quarter"] = df["transaction_date"].dt.quarter

# Lag features (weekly)
df["lag_1"] = df.groupby("product_id")["units_sold"].shift(1)
df["lag_2"] = df.groupby("product_id")["units_sold"].shift(2)

# Remove rows with missing lag values
df = df.dropna().reset_index(drop=True)

# Encode product
encoder = LabelEncoder()
df["product_encoded"] = encoder.fit_transform(df["product_id"])

# -----------------------------
# FINAL ML DATASET
# -----------------------------

ml_df = df[
    [
        "product_encoded",
        "month",
        "quarter",
        "unit_price",
        "lag_1",
        "lag_2",
        "units_sold"
    ]
].rename(columns={"units_sold": "target_units"})

# Save dataset
ml_df.to_csv("data/structured/ml_demand_dataset.csv", index=False)

print("✅ ML training dataset created successfully")
print(f"Total ML rows: {len(ml_df)}")
print(ml_df.head())
