# app/utils/config.py
from pydantic import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # LLM
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # Embeddings / local model
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Chroma path
    CHROMA_DB_PATH: str = str(Path.cwd() / "data" / "chroma_db")

    # Graph DB (Neo4j) optional - if empty, fallback to NetworkX
    NEO4J_URI: str = ""
    NEO4J_USER: str = ""
    NEO4J_PASSWORD: str = ""

    # Retriever
    TOP_K: int = 5

    # Memory
    MEMORY_MAX_TURNS: int = 12

    class Config:
        env_file = ".env"

settings = Settings()
