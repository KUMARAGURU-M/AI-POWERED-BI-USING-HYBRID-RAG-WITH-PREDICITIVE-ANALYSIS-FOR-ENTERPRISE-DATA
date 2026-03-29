import sqlite3
import pandas as pd
import joblib
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

DB_PATH = "data/structured/company.db"
MODEL_PATH = "models/demand_forecast_model.pkl"

conn = sqlite3.connect(DB_PATH)

df = pd.read_sql_query("""
SELECT
    transaction_date,
    product_id,
    units_sold,
    unit_price
FROM sales_transactions
ORDER BY transaction_date
""", conn)

conn.close()

# Encode product
encoder = LabelEncoder()
df["product_encoded"] = encoder.fit_transform(df["product_id"])

# Time features
df["transaction_date"] = pd.to_datetime(df["transaction_date"])
df["month"] = df["transaction_date"].dt.month
df["quarter"] = df["transaction_date"].dt.quarter

# Lag features
df["lag_1"] = df.groupby("product_id")["units_sold"].shift(1)
df["lag_2"] = df.groupby("product_id")["units_sold"].shift(2)

df.dropna(inplace=True)

X = df[[
    "product_encoded",
    "month",
    "quarter",
    "unit_price",
    "lag_1",
    "lag_2"
]]

y = df["units_sold"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, shuffle=False
)

model = LinearRegression()
model.fit(X_train, y_train)

joblib.dump(model, MODEL_PATH)

print("✅ Demand forecasting model trained & saved\n")

print("📊 Feature Coefficients:")
for col, coef in zip(X.columns, model.coef_):
    print(f"{col:15s} → {coef:.4f}")
