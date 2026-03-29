from app.agent.planner import create_agent_plan
from app.agent.executor import execute_plan
from app.utils.database import get_db_schema

# -----------------------------
# DEMO QUERIES TO PRE-CACHE
# -----------------------------

DEMO_QUERIES = [

    # FEATURE 1 — SQL
    "Show total sales for each product.",
    "What is the average unit price of each product?",

    # FEATURE 2 — VECTOR
    "Summarize the business performance from reports.",
    "What do the reports say about marketing and operations?",

    # FEATURE 3 — HYBRID RAG
    "Why was our performance strong in Quarter 1?",
    "Explain the relationship between sales numbers and business strategy.",

    # FEATURE 4 — DEMAND FORECASTING
    "Predict demand for Webcam Pro next quarter.",
    "What is the expected demand for Headphones next month?",

    # FEATURE 5 — WHAT-IF SCENARIO
    "What if we increase the price of Webcam Pro by 10%?",
    "What if we reduce the price of Mouse by 15%?",

    # FEATURE 6 — INVENTORY
    "Do we need to reorder Webcam Pro?",
    "What inventory action should we take for Printer?",

    # FEATURE 7 — ANOMALY DETECTION
    "Are there any abnormal sales patterns recently?",
    "Did Webcam Pro experience any unusual sales spikes?"
]


def warmup_cache():
    print("\n🔥 Warming up LLM cache...\n")

    schema = get_db_schema()

    for i, query in enumerate(DEMO_QUERIES, start=1):
        print(f"({i}/{len(DEMO_QUERIES)}) Caching → {query}")

        plan = create_agent_plan(query, schema)
        execute_plan(query, plan)

    print("\n✅ Cache warm-up complete.")
    print("You can now run the demo without consuming Gemini API.")


if __name__ == "__main__":
    warmup_cache()
