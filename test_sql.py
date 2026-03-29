from app.agent.planner import create_agent_plan
from app.agent.executor import execute_plan
from app.utils.database import get_db_schema

query = "Why was our performance strong in Q1?"

plan = create_agent_plan(query, get_db_schema())
result = execute_plan(query, plan)

print(result["final_summary"])
print(result["reasoning"])
print(result["chart_json"])
