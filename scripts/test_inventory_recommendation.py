from app.ml.inventory_recommender import recommend_inventory_action

# Example forecasted demand (use realistic value)
forecast_demand = 230

result = recommend_inventory_action(
    product_name="Webcam Pro",
    forecast_demand=forecast_demand
)

print("\n📦 INVENTORY RECOMMENDATION RESULT\n")
for k, v in result.items():
    print(f"{k}: {v}")
