from app.retrievers.sql_retriever import execute_sql_query
from app.retrievers.vector_retriever import execute_vector_search
from app.agent.fusion import generate_final_answer
from app.ml.predictor import predict_demand
from app.ml.scenario_engine import run_price_change_scenario
from app.ml.inventory_recommender import recommend_inventory_action
from app.ml.anomaly_detector import detect_sales_anomalies
from datetime import datetime


def resolve_future_time(month, quarter):
    """
    Converts natural language time expressions like 'next'
    into concrete numeric month and quarter values.
    """
    now = datetime.now()

    # Resolve month
    if isinstance(month, str) and month.lower() == "next":
        month = now.month + 1
        if month > 12:
            month = 1
    elif month is None:
        month = now.month

    # Resolve quarter
    if isinstance(quarter, str) and quarter.lower() == "next":
        quarter = (now.month - 1) // 3 + 2
        if quarter > 4:
            quarter = 1
    elif quarter is None:
        quarter = (now.month - 1) // 3 + 1

    return int(month), int(quarter)


def execute_plan(user_query: str, plan: dict) -> dict:
    """
    Executes the planner's actions and returns
    final answer + transparency artifacts.
    """

    sql_results = []
    vector_results = []
    ml_result = None
    scenario_result = None

    for action in plan.get("actions", []):
        tool = action.get("tool")
        query = action.get("query")

        # -------------------------
        # SQL RETRIEVER
        # -------------------------
        if tool == "sql_retriever" and query:
            df = execute_sql_query(query)
            sql_results.append({
                "query": query,
                "data": df
            })

        # -------------------------
        # VECTOR RETRIEVER
        # -------------------------
        elif tool == "vector_retriever" and query:
            docs = execute_vector_search(query)
            vector_results.append({
                "query": query,
                "data": docs
            })

        # -------------------------
        # ML PREDICTOR (FUTURE DEMAND)
        # -------------------------
        elif tool == "ml_predictor" and isinstance(query, dict):
            try:
                product = query.get("product")

                raw_month = query.get("month")
                raw_quarter = query.get("quarter")

                month, quarter = resolve_future_time(raw_month, raw_quarter)

                prediction = predict_demand(
                    product_name=product,
                    future_month=month,
                    future_quarter=quarter
                )

                ml_result = {
                    "type": "forecast",
                    "product": product,
                    "month": month,
                    "quarter": quarter,
                    "predicted_demand": prediction
                }

            except Exception as e:
                ml_result = {
                    "type": "forecast",
                    "error": str(e)
                }

        # -------------------------
        # SCENARIO SIMULATOR (WHAT-IF)
        # -------------------------
        elif tool == "scenario_simulator" and isinstance(query, dict):
            try:
                product = query.get("product")
                price_change = query.get("price_change_percent")

                now = datetime.now()
                month = now.month
                quarter = (month - 1) // 3 + 1

                scenario_result = run_price_change_scenario(
                    product_name=product,
                    price_change_percent=price_change,
                    target_month=month,
                    target_quarter=quarter
                )

            except Exception as e:
                scenario_result = {
                    "error": str(e)
                }

        # -------------------------
        # INVENTORY RECOMMENDER
        # -------------------------
        elif tool == "inventory_recommender" and isinstance(query, dict):
            try:
                product = query.get("product")

                now = datetime.now()
                month = now.month
                quarter = (month - 1) // 3 + 1

                # Attempt ML forecast
                try:
                    forecast_value = predict_demand(
                        product_name=product,
                        future_month=month,
                        future_quarter=quarter
                    )
                except Exception:
                    forecast_value = None

                # 🔁 FALLBACK: use recent average sales if ML fails
                if not isinstance(forecast_value, (int, float)):
                    df = execute_sql_query(f"""
                        SELECT AVG(units_sold) as avg_demand
                        FROM sales_transactions
                        WHERE product_id = '{product}'
                    """)

                    if df.empty or df.iloc[0]["avg_demand"] is None:
                        raise ValueError(
                            "Neither ML forecast nor historical demand is available."
                        )

                    forecast_value = float(df.iloc[0]["avg_demand"])

                inventory_result = recommend_inventory_action(
                    product_name=product,
                    forecast_demand=forecast_value
                )

                ml_result = {
                    "type": "inventory",
                    **inventory_result
                }

            except Exception as e:
                ml_result = {
                    "type": "inventory",
                    "error": str(e)
                }

        # -------------------------
        # ANOMALY DETECTOR
        # -------------------------
        elif tool == "anomaly_detector" and isinstance(query, dict):
            try:
                limit = query.get("limit", 10)

                anomalies = detect_sales_anomalies(limit=limit)

                ml_result = {
                    "type": "anomaly",
                    "count": len(anomalies),
                    "records": anomalies[
                        [
                            "transaction_date",
                            "product_id",
                            "units_sold",
                            "unit_price",
                            "rolling_avg_7",
                            "anomaly_score"
                        ]
                    ].to_dict(orient="records")
                }

            except Exception as e:
                ml_result = {
                    "type": "anomaly",
                    "error": str(e)
                }



    # -------------------------
    # FUSE ALL CONTEXT
    # -------------------------
    final_payload = generate_final_answer(
        user_query=user_query,
        sql_results=sql_results,
        vector_results=vector_results,
        ml_result=scenario_result or ml_result
    )

    return {
        "final_summary": final_payload["summary"],
        "chart_json": final_payload["chart_json"],
        "reasoning": final_payload["reasoning"],
        "raw_sql_results": sql_results,
        "raw_vector_results": vector_results,
        "ml_prediction": scenario_result or ml_result
    }
