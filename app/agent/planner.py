import os
import json
import re
import google.generativeai as genai
from dotenv import load_dotenv

# ✅ CACHE IMPORT
from app.utils.llm_cache import get_cached_response, set_cached_response

# --- ENV SETUP ---
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise EnvironmentError("GEMINI_API_KEY not found in .env")

genai.configure(api_key=API_KEY)

# ✅ Using lighter model to reduce rate limit pressure
MODEL = genai.GenerativeModel("gemini-2.5-flash-lite")
# MODEL = genai.GenerativeModel("gemini-3-flash")
# MODEL = genai.GenerativeModel("gemini-3.1-flash-lite")



def extract_json(text: str) -> dict:
    """
    Robust JSON extractor for LLM outputs.
    """
    text = text.replace("```json", "").replace("```", "").strip()
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("No JSON object found in model output")
    return json.loads(match.group(0))


def create_agent_plan(user_query: str, schema: str) -> dict:
    """
    Generates a Hybrid RAG + ML + Inventory execution plan using Gemini.
    """

    prompt = f"""
You are a Business Intelligence Planning Agent.

You MUST output ONLY valid JSON.
DO NOT explain anything outside JSON.
DO NOT use markdown.

TOOLS AVAILABLE:
1. sql_retriever → historical numerical data
2. vector_retriever → explanations and summaries
3. ml_predictor → future demand forecasting
4. scenario_simulator → what-if price impact analysis
5. inventory_recommender → inventory decision support
6. anomaly_detector → for detecting abnormal sales patterns

DATABASE SCHEMA:
{schema}

USER QUESTION:
"{user_query}"

RULES:
- Use sql_retriever for historical numbers
- Use vector_retriever for explanations
- Use BOTH for "what + why" questions (SQL first)
- Use ml_predictor ONLY for future-oriented questions
- Use scenario_simulator ONLY for hypothetical price changes
- Use inventory_recommender for stock / reorder decisions
- Use anomaly_detector for abnormal pattern detection

WHEN TO USE ml_predictor:
- predict, forecast, expected, future, next month, next quarter

WHEN TO USE scenario_simulator:
- what if, impact, increase price, decrease price, price change

WHEN TO USE inventory_recommender:
- reorder, inventory, stock, hold, reduce

WHEN TO USE anomaly_detector:
- anomaly, unusual, abnormal, spike, drop, irregular

ACTION FORMATS (STRICT):

ml_predictor:
{{
  "tool": "ml_predictor",
  "query": {{
    "product": "Webcam Pro",
    "month": 7,
    "quarter": 3
  }}
}}

scenario_simulator:
{{
  "tool": "scenario_simulator",
  "query": {{
    "product": "Webcam Pro",
    "price_change_percent": 10
  }}
}}

inventory_recommender:
{{
  "tool": "inventory_recommender",
  "query": {{
    "product": "Webcam Pro"
  }}
}}

anomaly_detector:
{{
  "tool": "anomaly_detector",
  "query": {{
    "limit": 10
  }}
}}

FINAL OUTPUT FORMAT:
{{
  "thought": "short reasoning",
  "actions": [
    {{
      "tool": "one of the tools above",
      "query": "string OR object depending on tool"
    }}
  ]
}}
"""

    try:
        # ===============================
        # ✅ STEP 1: CHECK CACHE FIRST
        # ===============================
        cached_plan = get_cached_response(prompt)
        if cached_plan:
            return cached_plan

        # ===============================
        # ✅ STEP 2: CALL GEMINI
        # ===============================
        response = MODEL.generate_content(prompt)
        plan = extract_json(response.text)

        # ===============================
        # ✅ STEP 3: SAVE TO CACHE
        # ===============================
        set_cached_response(prompt, plan)

        return plan

    except Exception as e:
        return {
            "thought": f"Planner error: {str(e)}",
            "actions": []
        }
