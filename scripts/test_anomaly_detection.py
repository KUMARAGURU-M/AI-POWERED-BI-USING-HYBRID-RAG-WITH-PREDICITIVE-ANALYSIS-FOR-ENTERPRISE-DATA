from app.ml.anomaly_detector import detect_sales_anomalies

anomalies = detect_sales_anomalies(limit=10)

print("\n🚨 DETECTED SALES ANOMALIES\n")
print(anomalies[
    [
        "transaction_date",
        "product_id",
        "units_sold",
        "unit_price",
        "rolling_avg_7",
        "anomaly_score"
    ]
])
