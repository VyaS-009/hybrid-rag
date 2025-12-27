# app/api/ingest.py
from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import JSONResponse
from app.core.langchain_ingest import run_full_ingest

router = APIRouter()

@router.post("/start")
def start_ingest(background: BackgroundTasks):
    background.add_task(run_full_ingest)
    return JSONResponse({"status": "ingest started in background"})
