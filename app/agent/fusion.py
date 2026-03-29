import os
import json
import re
import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv

# ✅ CACHE IMPORT
from app.utils.llm_cache import get_cached_response, set_cached_response

# --- ENV SETUP ---
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise EnvironmentError("GEMINI_API_KEY missing")

genai.configure(api_key=API_KEY)

# ✅ Use lite model to reduce API pressure
MODEL = genai.GenerativeModel("gemini-2.5-flash-lite")
# MODEL = genai.GenerativeModel("gemini-3-flash")

# -------------------------------------------------
# JSON EXTRACTION
# -------------------------------------------------
def extract_json(text: str) -> dict:
    text = text.replace("```json", "").replace("```", "").strip()
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("No JSON found in fusion output")
    return json.loads(match.group(0))


# -------------------------------------------------
# CONTEXT FORMATTERS
# -------------------------------------------------
def format_sql_context(sql_results: list) -> str:
    context = ""
    for item in sql_results:
        df = item["data"]
        context += f"\nSQL Query:\n{item['query']}\nResult:\n"
        context += df.to_markdown(index=False) if not df.empty else "No data\n"
    return context


def format_vector_context(vector_results: list) -> str:
    context = ""
    for item in vector_results:
        context += f"\nDocument Query:\n{item['query']}\nFindings:\n"
        for doc in item["data"]:
            context += f"- {doc}\n"
    return context


def format_ml_context(ml_result: dict) -> str:
    """
    Formats ML prediction, scenario, inventory or anomaly output safely.
    """
    if not ml_result:
        return "No ML output was generated."

    # ---------- ERROR ----------
    if "error" in ml_result:
        return f"ML ERROR:\n{ml_result.get('error')}"

    # ---------- FORECAST ----------
    if ml_result.get("type") == "forecast":
        return f"""
ML FORECAST RESULT:
Product: {ml_result.get('product')}
Target Month: {ml_result.get('month')}
Target Quarter: Q{ml_result.get('quarter')}
Predicted Demand: {ml_result.get('predicted_demand')} units
"""

    # ---------- INVENTORY ----------
    if ml_result.get("type") == "inventory":
        return f"""
INVENTORY RECOMMENDATION:
Product: {ml_result.get('product')}
Forecast Demand: {ml_result.get('forecast_demand')}
Current Stock: {ml_result.get('current_stock')}
Lead Time (days): {ml_result.get('lead_time_days')}
Recommended Action: {ml_result.get('recommended_action')}
Explanation: {ml_result.get('explanation')}
"""

    # ---------- ANOMALY ----------
    if ml_result.get("type") == "anomaly":
        context = "RECENT SALES ANOMALIES DETECTED:\n"
        for rec in ml_result.get("records", []):
            context += (
                f"- Date: {rec['transaction_date']}, "
                f"Product: {rec['product_id']}, "
                f"Units Sold: {rec['units_sold']}, "
                f"Expected Avg: {round(rec['rolling_avg_7'], 2)}, "
                f"Anomaly Score: {round(rec['anomaly_score'], 3)}\n"
            )
        return context

    # ---------- SCENARIO ----------
    return f"""
WHAT-IF SCENARIO RESULT:
Product: {ml_result.get('product')}
Scenario: {ml_result.get('scenario')}
Baseline Demand: {ml_result.get('baseline_demand')}
Scenario Demand: {ml_result.get('scenario_demand')}
Impact: {ml_result.get('impact_units')} units
Impact Percentage: {ml_result.get('impact_percent')}%
"""


# -------------------------------------------------
# FINAL FUSION (WITH CACHING)
# -------------------------------------------------
def generate_final_answer(
    user_query: str,
    sql_results: list,
    vector_results: list,
    ml_result: dict = None
) -> dict:
    """
    Fuses SQL + Vector + ML outputs into a final BI answer.
    """

    sql_context = format_sql_context(sql_results)
    vector_context = format_vector_context(vector_results)
    ml_context = format_ml_context(ml_result)

    prompt = f"""
You are a senior Business Intelligence Analyst.

You are given VERIFIED data from three sources:
1. Structured SQL data (historical facts)
2. Unstructured business reports (explanations)
3. Machine Learning outputs (forecast, scenario, inventory, anomaly)

---

SQL DATA:
{sql_context if sql_context else "No SQL data retrieved."}

---

DOCUMENT DATA:
{vector_context if vector_context else "No document data retrieved."}

---

ML OUTPUT:
{ml_context if ml_context else "No ML output requested."}

---

USER QUESTION:
"{user_query}"

---

INSTRUCTIONS:
- Answer clearly and concisely
- Use ML ONLY for future, scenario, inventory, or anomaly insights
- Base historical claims ONLY on SQL data
- Do NOT invent numbers
- If chartable, generate chart instructions
- Provide reasoning explaining HOW you answered

OUTPUT MUST BE VALID JSON:
{{
  "summary": "business-friendly answer",
  "chart_json": {{
    "type": "bar or line",
    "title": "chart title",
    "data": [
      {{ "label": "X", "value": 10 }}
    ]
  }} OR null,
  "reasoning": "short explanation of reasoning"
}}
"""

    try:
        # ===============================
        # ✅ STEP 1: CHECK CACHE
        # ===============================
        cached_answer = get_cached_response(prompt)
        if cached_answer:
            return cached_answer

        # ===============================
        # ✅ STEP 2: CALL GEMINI
        # ===============================
        response = MODEL.generate_content(prompt)
        final_answer = extract_json(response.text)

        # ===============================
        # ✅ STEP 3: SAVE TO CACHE
        # ===============================
        set_cached_response(prompt, final_answer)

        return final_answer

    except Exception as e:
        return {
            "summary": "Failed to generate final answer.",
            "chart_json": None,
            "reasoning": str(e)
        }
