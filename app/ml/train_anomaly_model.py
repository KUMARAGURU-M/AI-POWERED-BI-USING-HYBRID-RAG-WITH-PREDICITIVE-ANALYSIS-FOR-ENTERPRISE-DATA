import joblib
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from app.ml.feature_engineering import build_anomaly_features

MODEL_PATH = "models/sales_anomaly_model.pkl"
SCALER_PATH = "models/anomaly_scaler.pkl"


def train_anomaly_model():
    """
    Trains Isolation Forest on engineered sales features.
    """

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

    # Scale features (important for distance-based models)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Train Isolation Forest
    model = IsolationForest(
        n_estimators=200,
        contamination=0.05,
        random_state=42
    )

    model.fit(X_scaled)

    # Save model and scaler
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)

    print("✅ Anomaly detection model trained successfully")
    print(f"Model saved at: {MODEL_PATH}")
    print(f"Scaler saved at: {SCALER_PATH}")


if __name__ == "__main__":
    train_anomaly_model()
