from app.ml.predictor import predict_demand


def run_price_change_scenario(
    product_name: str,
    price_change_percent: float,
    target_month: int,
    target_quarter: int
) -> dict:
    """
    Simulates a price change scenario and compares
    baseline vs modified demand.
    """

    # --- BASELINE PREDICTION ---
    baseline_result = predict_demand(
        product_name=product_name,
        future_month=target_month,
        future_quarter=target_quarter
    )

    baseline_demand = baseline_result["predicted_demand"]
    base_price = baseline_result["price"]

    # --- APPLY PRICE CHANGE ---
    modified_price = base_price * (1 + price_change_percent / 100)

    scenario_result = predict_demand(
        product_name=product_name,
        future_month=target_month,
        future_quarter=target_quarter,
        override_price=modified_price
    )

    scenario_demand = scenario_result["predicted_demand"]

    # --- IMPACT ANALYSIS ---
    impact_units = scenario_demand - baseline_demand
    impact_percent = (impact_units / baseline_demand) * 100

    return {
        "product": product_name,
        "scenario": f"Price change {price_change_percent}%",
        "baseline_demand": round(baseline_demand, 2),
        "scenario_demand": round(scenario_demand, 2),
        "impact_units": round(impact_units, 2),
        "impact_percent": round(impact_percent, 2)
    }
