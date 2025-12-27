# app/main.py
from fastapi import FastAPI
from app.api import ingest, query

app = FastAPI(title="Hybrid-RAG LangGraph Research Assistant")

app.include_router(ingest.router, prefix="/ingest")
app.include_router(query.router, prefix="/api")
