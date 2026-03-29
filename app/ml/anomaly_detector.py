import joblib
import pandas as pd

from app.ml.feature_engineering import build_anomaly_features

MODEL_PATH = "models/sales_anomaly_model.pkl"
SCALER_PATH = "models/anomaly_scaler.pkl"


def detect_sales_anomalies(limit: int = 20):
    """
    Detects anomalies in sales transactions using Isolation Forest.
    Returns most recent anomalies.
    """

    # Load data
    df = build_anomaly_features()

    feature_cols = [
        "units_sold",
        "unit_price",
        "day_of_week",
        "week_of_month",
        "rolling_avg_7",
        "rolling_std_7"
    ]

    X = df[feature_cols]

    # Load model and scaler
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    X_scaled = scaler.transform(X)

    # Predict anomalies
    df["anomaly_score"] = model.decision_function(X_scaled)
    df["anomaly_flag"] = model.predict(X_scaled)

    # IsolationForest output:
    # -1 = anomaly, 1 = normal
    anomalies = df[df["anomaly_flag"] == -1]

    # Sort most extreme anomalies first
    anomalies = anomalies.sort_values("anomaly_score")

    return anomalies.head(limit)
