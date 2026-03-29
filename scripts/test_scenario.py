from app.ml.scenario_engine import run_price_change_scenario

result = run_price_change_scenario(
    product_name="Webcam Pro",
    price_change_percent=10,
    target_month=12,
    target_quarter=4
)

print("\n📊 SCENARIO RESULT")
for k, v in result.items():
    print(f"{k}: {v}")
