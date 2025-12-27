# app/core/vectorstore.py
import chromadb
from chromadb.config import Settings
from app.utils.config import settings
from pathlib import Path

client = None
COL_CHUNKS = "chunks"
COL_TRIPLES = "triples"

def get_client():
    global client
    if client is None:
        persist_dir = settings.CHROMA_DB_PATH
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=persist_dir))
    return client

def init_collections():
    c = get_client()
    existing = [col.name for col in c.list_collections()]
    if COL_CHUNKS not in existing:
        c.create_collection(COL_CHUNKS)
    if COL_TRIPLES not in existing:
        c.create_collection(COL_TRIPLES)

def add_chunk(id, text, embedding, metadata):
    c = get_client().get_collection(COL_CHUNKS)
    c.add(ids=[id], documents=[text], metadatas=[metadata], embeddings=[embedding])

def add_triple(id, text, embedding, metadata):
    c = get_client().get_collection(COL_TRIPLES)
    c.add(ids=[id], documents=[text], metadatas=[metadata], embeddings=[embedding])

def query_chunks_by_embedding(query_emb, top_k=5):
    c = get_client().get_collection(COL_CHUNKS)
    res = c.query(query_embeddings=[query_emb], n_results=top_k)
    return res

def persist():
    get_client().persist()
