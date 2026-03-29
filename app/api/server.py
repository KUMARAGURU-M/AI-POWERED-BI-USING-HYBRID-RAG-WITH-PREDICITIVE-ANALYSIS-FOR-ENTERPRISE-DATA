from fastapi import FastAPI
from pydantic import BaseModel

from app.agent.planner import create_agent_plan
from app.agent.executor import execute_plan
from app.utils.database import get_db_schema

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ✅ ADD THIS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str


@app.post("/ask")
def ask_question(request: QueryRequest):
    try:
        schema = get_db_schema()
        plan = create_agent_plan(request.query, schema)
        result = execute_plan(request.query, plan)

        return result

    except Exception as e:
        return {"error": str(e)}