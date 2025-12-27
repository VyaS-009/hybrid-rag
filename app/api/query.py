# app/api/query.py
from fastapi import APIRouter
from pydantic import BaseModel
from app.core.agent_orchestrator import run_query

router = APIRouter()

class QueryIn(BaseModel):
    session_id: str = "default"
    question: str

@router.post("/query")
def query(q: QueryIn):
    out = run_query(q.session_id, q.question)
    return out
