from app.ml.feature_engineering import build_anomaly_features

df = build_anomaly_features()

print("\n🔍 FEATURE ENGINEERING OUTPUT\n")
print(df.head(15))
print("\nTotal rows:", len(df))
